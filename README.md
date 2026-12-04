<picture>
  <source media="(prefers-reduced-motion: no-preference)" srcset="assets/project-cover-motion.webp">
  <img src="assets/project-cover.webp" alt="Wearable sensor and activity signals on a running track">
</picture>

# Physical Activity Monitoring Research

**Data Science Research Methods | Wearable sensor analytics | Predictive modelling**

This academic project investigates how readings from wearable inertial measurement units (IMUs) and a heart-rate monitor can support activity-related predictive modelling. The assignment uses a simulated product-development scenario for Trivisio; it is not a claim of employment at Trivisio.

[Research notebook](Report%202.ipynb) · [Original assignment](#original-assignment-brief)

## Research context

The supplied brief asks for an actionable predictive hypothesis involving activityID, a justified mathematical model, feature selection or interpretation, evidence-supported conclusions and recommendations for software or hardware improvements.

## Dataset profile

| Property | Description |
| --- | --- |
| Participants | 9 |
| Activities | 12 recommended; 6 optional |
| Sensors | 3 IMUs (dominant wrist, chest, dominant ankle) and heart-rate monitor |
| Record grain | One receiver reading |
| Attributes | 54 |
| Source format | Subject-level .dat files |

| Column positions (1-based) | Description |
| --- | --- |
| 1 | Timestamp |
| 2 | Activity ID |
| 3 | Heart rate (bpm) |
| 4–20 | Wrist IMU readings |
| 21–37 | Chest IMU readings |
| 38–54 | Ankle IMU readings |

IMUs measure acceleration, angular rate, magnetic field, temperature and orientation. The dataset description above is drawn from the assignment brief, not a new inspection of the raw files.

## Research workflow — recommended review framework

```mermaid
flowchart TD
 A[Subject-level sensor files] --> B[Schema and missing-value audit]
 B --> C[Exploratory analysis by activity and subject]
 C --> D[Feature engineering and selection]
 D --> E[Subject-aware validation split]
 E --> F[Baseline and candidate models]
 F --> G[Evaluation and error analysis]
 G --> H[Actionable recommendations]
```

The diagram is a proposed review framework; consult the notebook for the actual implemented methods.

## Reproducibility and evaluation

- Inspect the notebook's imports, data paths, model definitions and stored outputs before attempting a rerun.
- Obtain the original dataset and protocol documents through their authorised distribution source.
- Verify missing values, class imbalance and subject-level separation to avoid leakage.
- For activity classification, assess per-class precision, recall, F1 and confusion matrices; for alternative targets, select appropriate metrics.
- Do not infer model performance from the assignment brief. Results, model choices and findings require notebook verification.

## Repository contents

| File | Purpose |
| --- | --- |
| [Report 2.ipynb](Report%202.ipynb) | Existing research analysis notebook |
| [assets/research-cover.svg](assets/research-cover.svg) | Portfolio cover |
| README.md | Research overview and reproduction guidance |

The original local dataset and supporting documents have not yet been imported. Participant-level records should only be distributed when permissions and de-identification requirements are established.

## Original assignment brief

<details>
<summary>Expand original coursework instructions (preserved)</summary>

You are employed as a data scientist at Trivisio. At the moment we are trying to sell the new Colibri Wireless unit, which is an inertial measurement unit (IMU). It is made up of 3 sensors to measure acceleration, angular rate and magnetic field, and separates sensor to measure temperature and orientation. We want our product to be superior to our main competitors: Wireless InertiaCube3 by InterSense, MTw Awinda by Xsens, T40s by Vicon, and OptoTrak 3020 by Optotrak Certus. 

 

We have collected data from 9 subjects who wore 3 IMUs and a heart-rate monitor. They each conducted 12 different physical activities (e.g., walking, cycling, playing football), with some conducting an additional 6 extra activities. The data is stored in individual .dat files per each subject. Each row in the dataset represents a single reading on the companion unit (a dongle that plugs into a computer to act as a receiver for the data), containing 54 attributes:

timestamp
activityID
heart-rate bpm (beats per minute)
(4-20) IMU readings from the unit attached to the wrist on the dominant arm
(21-37) IMU readings from the unit attached to the chest
(38-54) IMU readings from the unit attached to the ankle on the dominant leg
The full dataset can be downloaded from here: Dataset.zip Download Dataset.zip (you will need to unzip the file to get access to the following files).

DataCollectionProtocol tells you about how the data was collected for each participant
DescriptionOfActivities gives you an outline of each of the activities
PerformanceActivitiesSummary tells you how long each subject spent doing each activity
subjectInformation gives you relevant information about the characteristics of each subject
TrivisioColibriwirelessBrochure is the advert we released about the Colibri Wireless unit
Report2_data_info gives you an overview of the above documents and information
Protocol/ is the directory that contains all the dat files for the subjects conducting the 12 recommended activities
Optional/ is the directory that contains all the dat files for the subjects who conducted the 6 optional activities
 

I want you to come up with a predictive hypothesis using the data available that you can use a mathematical model to answer. This hypothesis needs to be actionable, but it is up to you decide on how it is actionable (that is, you can come develop your own impact and interpretation of the model). Actionable here means that you recommend some policy changes, additional software or addition/reduction of hardware. So it is up to you to choose explanatory variables and a response variable, but the model needs to at least include the activityID (it could be an explanatory variance or a response variable). You also need to justify why the other features are not helpful in your model - this does not need to be using feature selection (though you should be doing this at some point in the modelling process), it can be through interpretation. 

For example, my predictive hypothesis could be: what activities can I predict using heart rate bpm, age, height, weight, resting HR, max HR, average acceleration, variance of the acceleration, average angular rate and variance of the angular rate? My actionable insight could be: given the mathematical model, I have developed software that predicts the type of activity and automatically writes it down in the activity tracker. I decided not to use dominant hand and sex because there is not enough data for each of the classes, I found temperature is strongly correlated to heart rate bpm (I have not checked this, this is a fictional example), and magnetic field and orientation only really provide information about location. 

This should be treated as a real report - you must imagine that you have this job and that I am your boss at Trivisio. Despite the presence of the code cells (a necessity of the module assessment) all other aspects should be like a report you would submit to your boss. Explain your reasoning, back up your claims with evidence. Provide valid, supported conclusions in natural language and give specific recommendations for actions. Reports full of typos, irrelevant or unreadable data plots, and without conclusions would get you fired; here they will receive failing grades.


</details>
