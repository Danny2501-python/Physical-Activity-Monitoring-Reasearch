"""Reconstruct the original local research ZIP and publish only verified bytes.

Large PAMAP2 recordings are obtained from UCI and checked against the original
research archive. ZIP headers and resource metadata come from the recipe.
"""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import shutil
import urllib.error
import urllib.parse
import urllib.request
import zipfile
import zlib

CHUNK = 1024 * 1024

def digest(path):
    with path.open('rb') as source:
        return hashlib.file_digest(source, 'sha256').hexdigest()

def checked_file(path, expected):
    return path.is_file() and digest(path) == expected

def load_dataset(recipe, work, local_archive=None):
    cache = work / 'dataset'
    cache.mkdir(parents=True, exist_ok=True)
    expected = recipe['dataset_files_sha256']
    missing = {key for key, sha in expected.items() if not checked_file(cache / key, sha)}
    if not missing:
        return cache
    source = Path(local_archive) if local_archive else work / 'uci-download.zip'
    if not local_archive and not source.is_file():
        errors = []
        for url in recipe['dataset_urls']:
            try:
                request = urllib.request.Request(url, headers={'User-Agent': 'PAMAP2-research-archive/1.0'})
                with urllib.request.urlopen(request, timeout=180) as response, source.open('wb') as target:
                    shutil.copyfileobj(response, target, CHUNK)
                if not zipfile.is_zipfile(source):
                    raise ValueError('Downloaded response is not a ZIP archive')
                break
            except Exception as error:
                source.unlink(missing_ok=True)
                errors.append(type(error).__name__ + ': ' + str(error))
        if not source.is_file():
            raise RuntimeError('Dataset download failed: ' + ' | '.join(errors))
    archive = source
    with zipfile.ZipFile(source) as outer:
        names = outer.namelist()
        dataset_zip = next((name for name in names if name.endswith('PAMAP2_Dataset.zip')), None)
        if dataset_zip:
            archive = work / 'uci-pamap2.zip'
            if not archive.exists():
                with outer.open(dataset_zip) as origin, archive.open('wb') as target:
                    shutil.copyfileobj(origin, target, CHUNK)
    with zipfile.ZipFile(archive) as dataset:
        for key in sorted(missing):
            candidates = [name for name in dataset.namelist()
                          if not name.startswith('__MACOSX/') and (name == key or name.endswith('/' + key))]
            if len(candidates) != 1:
                raise ValueError('Dataset member is missing or ambiguous: ' + key)
            target = cache / key
            target.parent.mkdir(parents=True, exist_ok=True)
            with dataset.open(candidates[0]) as origin, target.open('wb') as output:
                shutil.copyfileobj(origin, output, CHUNK)
            if digest(target) != expected[key]:
                raise ValueError('UCI dataset bytes differ from original archive: ' + key)
            print('Verified dataset member', key, flush=True)
    return cache

def reconstruct(key, recipe, work, repo, dataset_cache, built):
    spec = recipe['archives'][key]
    target = work / spec['name']
    if key in built:
        return built[key]
    if checked_file(target, spec['sha256']):
        built[key] = target
        return target
    partial = target.with_name(target.name + '.partial')
    with partial.open('wb') as output:
        for entry in spec['entries']:
            output.write(base64.b64decode(entry['prefix']))
            source = entry['source']
            compressed_hash = hashlib.sha256()
            if 'compressed_base64' in source:
                compressed = base64.b64decode(source['compressed_base64'])
                raw = zlib.decompress(compressed, -15) if entry['method'] == 8 else compressed
                if hashlib.sha256(raw).hexdigest() != entry['sha256']:
                    raise ValueError('Literal source mismatch: ' + entry['name'])
                output.write(compressed)
                compressed_hash.update(compressed)
            else:
                if 'dataset' in source:
                    origin = dataset_cache / source['dataset']
                elif 'archive' in source:
                    origin = reconstruct(source['archive'], recipe, work, repo, dataset_cache, built)
                elif 'repository_delta' in source:
                    patch = json.loads((repo / source['repository_delta']).read_text())
                    base = (repo / patch['base_file']).read_text().splitlines(keepends=True)
                    origin = work / ('source-' + entry['sha256'] + '.ipynb')
                    if not checked_file(origin, entry['sha256']):
                        with origin.open('w', newline='') as materialized:
                            for segment in patch['segments']:
                                if 'copy' in segment:
                                    first, last = segment['copy']
                                    materialized.write(''.join(base[first:last]))
                                else:
                                    materialized.write(segment['add'])
                else:
                    origin = (repo / source['repository_file']).resolve()
                    if not origin.is_relative_to(repo.resolve()):
                        raise ValueError('Repository source path escapes root')
                raw_hash = hashlib.sha256()
                compressor = zlib.compressobj(6, zlib.DEFLATED, -15)
                with origin.open('rb') as stream:
                    while block := stream.read(CHUNK):
                        raw_hash.update(block)
                        encoded = compressor.compress(block) if entry['method'] == 8 else block
                        output.write(encoded)
                        compressed_hash.update(encoded)
                if entry['method'] == 8:
                    encoded = compressor.flush()
                    output.write(encoded)
                    compressed_hash.update(encoded)
                if raw_hash.hexdigest() != entry['sha256']:
                    raise ValueError('Source mismatch: ' + entry['name'])
            if compressed_hash.hexdigest() != entry['compressed_sha256']:
                raise ValueError('Compressed payload mismatch for ' + entry['name'] +
                                 '; zlib runtime ' + zlib.ZLIB_RUNTIME_VERSION)
            print('Verified archive payload', key, entry['name'], flush=True)
        output.write(base64.b64decode(spec['tail']))
    if partial.stat().st_size != spec['size'] or digest(partial) != spec['sha256']:
        raise ValueError('Final archive does not exactly match original: ' + key)
    partial.replace(target)
    built[key] = target
    return target

def api_json(method, url, token, payload=None):
    body = json.dumps(payload).encode() if payload is not None else None
    request = urllib.request.Request(
        url, data=body, method=method,
        headers={'Authorization': 'Bearer ' + token,
                 'Accept': 'application/vnd.github+json',
                 'X-GitHub-Api-Version': '2022-11-28',
                 'Content-Type': 'application/json',
                 'User-Agent': 'verified-research-archive'})
    with urllib.request.urlopen(request, timeout=120) as response:
        return json.load(response)

def publish(archive, spec, repository, target_commit, work):
    token = os.environ.get('GH_TOKEN')
    if not token:
        raise RuntimeError('GH_TOKEN is required for publishing')
    api = 'https://api.github.com/repos/' + repository
    tag = 'research-method-' + spec['sha256'][:12]
    try:
        release = api_json('GET', api + '/releases/tags/' + tag, token)
    except urllib.error.HTTPError as error:
        if error.code != 404:
            raise
        release = api_json('POST', api + '/releases', token, {
            'tag_name': tag, 'target_commitish': target_commit,
            'name': 'Data Science Research Method — original archive',
            'draft': True,
            'body': (
                'Original research ZIP reconstructed and verified byte-for-byte by SHA-256.\n\n'
                'Filename: ' + archive.name + '\n\n'
                'SHA-256: `' + spec['sha256'] + '`\n\n'
                'Size: ' + str(spec['size']) + ' bytes.\n\n'
                'Includes the research reports, notebooks, PAMAP2 recordings, nested archive '
                'and original archive metadata. All payloads are verified before publishing.\n\n'
                'Dataset source: [PAMAP2, UCI](https://doi.org/10.24432/C5NW2H). '
                'Reiss, A. (2012). PAMAP2 Physical Activity Monitoring. '
                'UCI lists the dataset under CC BY 4.0.\n\n'
                'Repository source files remain available for browsing.'
            )})
    checksum = work / 'SHA256SUMS.txt'
    checksum.write_text(spec['sha256'] + '  ' + archive.name + '\n')
    upload_base = release['upload_url'].split('{', 1)[0]
    for path in [archive, checksum]:
        expected = 'sha256:' + digest(path)
        existing = next((asset for asset in release['assets'] if asset['name'] in {path.name, path.name.replace(' ', '.')}), None)
        if existing:
            if existing.get('digest') != expected:
                raise RuntimeError('Existing asset requires review: ' + path.name)
            print('Release asset already verified', path.name, flush=True)
            continue
        url = upload_base + '?name=' + urllib.parse.quote(path.name)
        with path.open('rb') as content:
            request = urllib.request.Request(
                url, data=content, method='POST',
                headers={'Authorization': 'Bearer ' + token,
                         'Accept': 'application/vnd.github+json',
                         'Content-Type': 'application/zip' if path.suffix == '.zip' else 'text/plain',
                         'Content-Length': str(path.stat().st_size),
                         'User-Agent': 'verified-research-archive'})
            with urllib.request.urlopen(request, timeout=1800) as response:
                asset = json.load(response)
        if asset['size'] != path.stat().st_size or asset.get('digest') != expected:
            raise RuntimeError('Release asset verification failed: ' + path.name)
        print('Uploaded and verified', path.name, flush=True)
    if release['draft']:
        release = api_json('PATCH', api + '/releases/' + str(release['id']), token, {'draft': False})
    print('Published release', release['html_url'], flush=True)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--work-dir', type=Path, required=True)
    parser.add_argument('--local-dataset-archive', type=Path)
    parser.add_argument('--publish', action='store_true')
    parser.add_argument('--repository')
    parser.add_argument('--target')
    args = parser.parse_args()
    repo = Path(__file__).resolve().parents[1]
    recipe = json.loads((repo / 'scripts/research-archive-recipe.json').read_text())
    work = args.work_dir.resolve()
    work.mkdir(parents=True, exist_ok=True)
    spec = recipe['archives']['outer']
    archive = work / spec['name']
    if not checked_file(archive, spec['sha256']):
        dataset = load_dataset(recipe, work, args.local_dataset_archive)
        archive = reconstruct('outer', recipe, work, repo, dataset, {})
    print('Original ZIP verified', spec['sha256'], archive.stat().st_size, flush=True)
    if args.publish:
        if not args.repository or not args.target:
            parser.error('--publish requires --repository and --target')
        publish(archive, spec, args.repository, args.target, work)

if __name__ == '__main__':
    main()
