import pandas as pd
import matplotlib.pyplot as plt

# Load Excel file
file_path = "data/EduPro Online Platform.xlsx"

courses = pd.read_excel(
    file_path,
    sheet_name="Courses"
)

print("Course Quality Analysis")

print("\nCourse Dataset Shape:")
print(courses.shape)

print("\nCourse Data:")
print(courses.head())
# Average Course Rating by Category

category_rating = (
    courses.groupby("CourseCategory")["CourseRating"]
    .mean()
    .sort_values(ascending=False)
)

print("\nAverage Course Rating by Category:")
print(category_rating)

plt.figure(figsize=(10, 5))

plt.bar(
    category_rating.index,
    category_rating.values,
    edgecolor="black"
)

plt.title("Average Course Rating by Category")
plt.xlabel("Course Category")
plt.ylabel("Average Course Rating")

plt.xticks(rotation=45, ha="right")

plt.tight_layout()
plt.show()
# Average Course Rating by Course Level

level_rating = (
    courses.groupby("CourseLevel")["CourseRating"]
    .mean()
    .sort_values(ascending=False)
)

print("\nAverage Course Rating by Course Level:")
print(level_rating)

plt.figure(figsize=(8, 5))

plt.bar(
    level_rating.index,
    level_rating.values,
    edgecolor="black"
)

plt.title("Average Course Rating by Course Level")
plt.xlabel("Course Level")
plt.ylabel("Average Course Rating")

plt.tight_layout()
plt.show()
# Course Rating Heatmap - Category vs Level

category_level_rating = (
    courses
    .groupby(["CourseCategory", "CourseLevel"])["CourseRating"]
    .mean()
    .unstack()
)

print("\nAverage Course Rating by Category and Level:")
print(category_level_rating)

plt.figure(figsize=(10, 6))

plt.imshow(
    category_level_rating,
    aspect="auto"
)

plt.colorbar(label="Average Course Rating")

plt.title("Course Rating Heatmap: Category vs Level")
plt.xlabel("Course Level")
plt.ylabel("Course Category")

plt.xticks(
    range(len(category_level_rating.columns)),
    category_level_rating.columns,
    rotation=45
)

plt.yticks(
    range(len(category_level_rating.index)),
    category_level_rating.index
)

# Display values inside the heatmap
for i in range(len(category_level_rating.index)):
    for j in range(len(category_level_rating.columns)):
        value = category_level_rating.iloc[i, j]
        if pd.notna(value):
            plt.text(j, i, f"{value:.2f}", ha="center", va="center")

plt.tight_layout()
plt.show()
# Course Price vs Course Rating

price_rating_corr = courses["CoursePrice"].corr(
    courses["CourseRating"]
)

print("\nCourse Price vs Course Rating Correlation:")
print(price_rating_corr)

plt.figure(figsize=(8, 5))

plt.scatter(
    courses["CoursePrice"],
    courses["CourseRating"]
)

plt.title("Course Price vs Course Rating")
plt.xlabel("Course Price")
plt.ylabel("Course Rating")

plt.tight_layout()
plt.show()
# Course Duration vs Course Rating

duration_rating_corr = courses["CourseDuration"].corr(
    courses["CourseRating"]
)

print("\nCourse Duration vs Course Rating Correlation:")
print(duration_rating_corr)

plt.figure(figsize=(8, 5))

plt.scatter(
    courses["CourseDuration"],
    courses["CourseRating"]
)

plt.title("Course Duration vs Course Rating")
plt.xlabel("Course Duration")
plt.ylabel("Course Rating")

plt.tight_layout()
plt.show()
# Average Course Rating by Course Type

type_rating = (
    courses.groupby("CourseType")["CourseRating"]
    .mean()
    .sort_values(ascending=False)
)

print("\nAverage Course Rating by Course Type:")
print(type_rating)

plt.figure(figsize=(8, 5))

plt.bar(
    type_rating.index,
    type_rating.values,
    edgecolor="black"
)

plt.title("Average Course Rating by Course Type")
plt.xlabel("Course Type")
plt.ylabel("Average Course Rating")

plt.xticks(rotation=45, ha="right")

plt.tight_layout()
plt.show()
# Course Enrollment Analysis

transactions = pd.read_excel(
    file_path,
    sheet_name="Transactions"
)

course_enrollment = (
    transactions
    .groupby("CourseID")
    .size()
    .reset_index(name="EnrollmentCount")
)

course_enrollment = course_enrollment.merge(
    courses[
        [
            "CourseID",
            "CourseName",
            "CourseCategory",
            "CourseLevel",
            "CourseRating"
        ]
    ],
    on="CourseID",
    how="left"
)

course_enrollment = course_enrollment.sort_values(
    by="EnrollmentCount",
    ascending=False
)

print("\nTop 10 Most Enrolled Courses:")
print(
    course_enrollment.head(10).to_string(index=False)
)

print("\nBottom 10 Least Enrolled Courses:")
print(
    course_enrollment.tail(10)
    .sort_values("EnrollmentCount")
    .to_string(index=False)
)
# Course Rating vs Enrollment

rating_enrollment_corr = course_enrollment["CourseRating"].corr(
    course_enrollment["EnrollmentCount"]
)

print("\nCourse Rating vs Enrollment Correlation:")
print(rating_enrollment_corr)

plt.figure(figsize=(8, 5))

plt.scatter(
    course_enrollment["CourseRating"],
    course_enrollment["EnrollmentCount"]
)

plt.title("Course Rating vs Enrollment")
plt.xlabel("Course Rating")
plt.ylabel("Enrollment Count")

plt.tight_layout()
plt.show()
# Course Quality Summary

average_course_rating = courses["CourseRating"].mean()
average_course_price = courses["CoursePrice"].mean()
average_course_duration = courses["CourseDuration"].mean()

highest_rated_category = category_rating.index[0]
highest_category_rating = category_rating.iloc[0]

highest_rated_level = level_rating.index[0]
highest_level_rating = level_rating.iloc[0]

highest_rated_type = type_rating.index[0]
highest_type_rating = type_rating.iloc[0]

most_enrolled_course = course_enrollment.iloc[0]["CourseName"]
most_enrolled_count = course_enrollment.iloc[0]["EnrollmentCount"]

print("\n" + "=" * 50)
print("COURSE QUALITY SUMMARY")
print("=" * 50)

print(f"Average Course Rating: {average_course_rating:.2f}")
print(f"Average Course Price: {average_course_price:.2f}")
print(f"Average Course Duration: {average_course_duration:.2f}")

print(
    f"Highest Rated Category: "
    f"{highest_rated_category} ({highest_category_rating:.2f})"
)

print(
    f"Highest Rated Course Level: "
    f"{highest_rated_level} ({highest_level_rating:.2f})"
)

print(
    f"Highest Rated Course Type: "
    f"{highest_rated_type} ({highest_type_rating:.2f})"
)

print(
    f"Most Enrolled Course: "
    f"{most_enrolled_course} ({most_enrolled_count} enrollments)"
)

print(
    f"Course Rating vs Enrollment Correlation: "
    f"{rating_enrollment_corr:.2f}"
)

print("=" * 50)