import pandas as pd
import matplotlib.pyplot as plt

# Load Excel file
file_path = "data/EduPro Online Platform.xlsx"

teachers = pd.read_excel(
    file_path,
    sheet_name="Teachers"
)

print("Experience & Instructor Impact Analysis")

print("\nTeacher Dataset Shape:")
print(teachers.shape)

print("\nTeacher Data:")
print(teachers.head())
# Create Experience Groups

experience_bins = [0, 2, 5, 10, 20, float("inf")]
experience_labels = [
    "0-2 Years",
    "3-5 Years",
    "6-10 Years",
    "11-20 Years",
    "20+ Years"
]

teachers["ExperienceGroup"] = pd.cut(
    teachers["YearsOfExperience"],
    bins=experience_bins,
    labels=experience_labels,
    include_lowest=True
)

# Average ratings by experience group
experience_summary = (
    teachers
    .groupby("ExperienceGroup", observed=False)
    .agg(
        AverageTeacherRating=("TeacherRating", "mean"),
        InstructorCount=("TeacherID", "count")
    )
    .reset_index()
)

print("\nExperience Group Summary:")
print(experience_summary)
# Experience Group vs Average Teacher Rating

plt.figure(figsize=(9, 5))

plt.bar(
    experience_summary["ExperienceGroup"].astype(str),
    experience_summary["AverageTeacherRating"],
    edgecolor="black"
)

plt.title("Average Teacher Rating by Experience Group")
plt.xlabel("Experience Group")
plt.ylabel("Average Teacher Rating")

plt.xticks(rotation=30)

plt.tight_layout()
plt.show()
# Experience vs Teacher Rating Correlation

experience_teacher_corr = teachers["YearsOfExperience"].corr(
    teachers["TeacherRating"]
)

print("\nExperience vs Teacher Rating Correlation:")
print(experience_teacher_corr)
# Load Courses and Transactions

courses = pd.read_excel(
    file_path,
    sheet_name="Courses"
)

transactions = pd.read_excel(
    file_path,
    sheet_name="Transactions"
)

# Create integrated dataset
# Create integrated dataset
experience_course_data = (
    transactions
    .merge(
        teachers[
            [
                "TeacherID",
                "Expertise",
                "YearsOfExperience",
                "TeacherRating"
            ]
        ],
        on="TeacherID",
        how="left"
    )
    .merge(
        courses[
            [
                "CourseID",
                "CourseRating"
            ]
        ],
        on="CourseID",
        how="left"
    )
)

print("\nExperience-Course Dataset:")
print(experience_course_data.head())
# Experience vs Course Rating Correlation

experience_course_corr = (
    experience_course_data["YearsOfExperience"]
    .corr(experience_course_data["CourseRating"])
)

print("\nExperience vs Course Rating Correlation:")
print(experience_course_corr)
# Experience vs Course Rating

plt.figure(figsize=(8, 5))

plt.scatter(
    experience_course_data["YearsOfExperience"],
    experience_course_data["CourseRating"]
)

plt.title("Teaching Experience vs Course Rating")
plt.xlabel("Years of Experience")
plt.ylabel("Course Rating")

plt.tight_layout()
plt.show()
# Experience Threshold Analysis

experience_threshold = (
    teachers
    .groupby("ExperienceGroup", observed=False)
    .agg(
        AverageTeacherRating=("TeacherRating", "mean"),
        AverageExperience=("YearsOfExperience", "mean"),
        InstructorCount=("TeacherID", "count")
    )
    .reset_index()
)

print("\nExperience Threshold Analysis:")
print(experience_threshold)
# Experience Analysis Summary

print("\n" + "=" * 50)
print("EXPERIENCE ANALYSIS SUMMARY")
print("=" * 50)

print(
    f"Experience vs Teacher Rating Correlation: "
    f"{experience_teacher_corr:.3f}"
)

print(
    f"Experience vs Course Rating Correlation: "
    f"{experience_course_corr:.3f}"
)

print("\nAverage Rating by Experience Group:")
print(
    experience_threshold[
        [
            "ExperienceGroup",
            "AverageTeacherRating",
            "InstructorCount"
        ]
    ].to_string(index=False)
)

print("=" * 50)
# Expertise Performance Analysis

expertise_performance = (
    experience_course_data
    .groupby("Expertise")
    .agg(
        InstructorCount=("TeacherID", "nunique"),
        AverageExperience=("YearsOfExperience", "mean"),
        AverageTeacherRating=("TeacherRating", "mean"),
        AverageCourseRating=("CourseRating", "mean")
    )
    .reset_index()
    .sort_values(
        by="AverageCourseRating",
        ascending=False
    )
)

print("\nExpertise Performance Analysis:")
print(
    expertise_performance.to_string(index=False)
)
# Expertise vs Course Rating

expertise_chart = expertise_performance.sort_values(
    by="AverageCourseRating",
    ascending=True
)

plt.figure(figsize=(10, 6))

plt.barh(
    expertise_chart["Expertise"],
    expertise_chart["AverageCourseRating"],
    edgecolor="black"
)

plt.title("Average Course Rating by Instructor Expertise")
plt.xlabel("Average Course Rating")
plt.ylabel("Instructor Expertise")

plt.tight_layout()
plt.show()
# Experience & Expertise Summary

highest_expertise = expertise_performance.iloc[0]["Expertise"]
highest_expertise_rating = expertise_performance.iloc[0]["AverageCourseRating"]

lowest_expertise = expertise_performance.iloc[-1]["Expertise"]
lowest_expertise_rating = expertise_performance.iloc[-1]["AverageCourseRating"]

print("\n" + "=" * 55)
print("EXPERIENCE & EXPERTISE SUMMARY")
print("=" * 55)

print(
    f"Experience vs Teacher Rating Correlation: "
    f"{experience_teacher_corr:.3f}"
)

print(
    f"Experience vs Course Rating Correlation: "
    f"{experience_course_corr:.3f}"
)

print(
    f"Highest Performing Expertise: "
    f"{highest_expertise} ({highest_expertise_rating:.2f})"
)

print(
    f"Lowest Performing Expertise: "
    f"{lowest_expertise} ({lowest_expertise_rating:.2f})"
)

print("=" * 55)