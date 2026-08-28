import pandas as pd
import matplotlib.pyplot as plt

# Load Excel file
file_path = "data/EduPro Online Platform.xlsx"

teachers = pd.read_excel(
    file_path,
    sheet_name="Teachers"
)

print("Instructor Performance Analysis")

# Create instructor leaderboard
instructor_leaderboard = teachers[
    [
        "TeacherID",
        "TeacherName",
        "Expertise",
        "YearsOfExperience",
        "TeacherRating"
    ]
].sort_values(
    by="TeacherRating",
    ascending=False
)

print("\nInstructor Leaderboard:")
print(instructor_leaderboard.to_string(index=False))
# Load Courses and Transactions
courses = pd.read_excel(
    file_path,
    sheet_name="Courses"
)

transactions = pd.read_excel(
    file_path,
    sheet_name="Transactions"
)

# Course performance by teacher
course_performance = (
    transactions
    .merge(
        courses[["CourseID", "CourseRating"]],
        on="CourseID",
        how="left"
    )
    .groupby("TeacherID")
    .agg(
        EnrollmentCount=("TransactionID", "count"),
        AverageCourseRating=("CourseRating", "mean"),
        CourseCount=("CourseID", "nunique")
    )
    .reset_index()
)

# Add performance data to instructor leaderboard
instructor_leaderboard = instructor_leaderboard.merge(
    course_performance,
    on="TeacherID",
    how="left"
)

# Sort by teacher rating
instructor_leaderboard = instructor_leaderboard.sort_values(
    by="TeacherRating",
    ascending=False
)

print("\nUpdated Instructor Performance Leaderboard:")
print(instructor_leaderboard.to_string(index=False))
# Create Instructor Performance Tiers
def performance_tier(rating):
    if rating >= 4.5:
        return "High"
    elif rating >= 3.5:
        return "Medium"
    else:
        return "Low"


instructor_leaderboard["PerformanceTier"] = (
    instructor_leaderboard["TeacherRating"]
    .apply(performance_tier)
)

print("\nInstructor Performance Tiers:")
print(
    instructor_leaderboard[
        [
            "TeacherName",
            "TeacherRating",
            "PerformanceTier",
            "EnrollmentCount",
            "AverageCourseRating",
            "CourseCount"
        ]
    ].to_string(index=False)
)
# Average Enrollment by Performance Tier
tier_enrollment = (
    instructor_leaderboard
    .groupby("PerformanceTier")["EnrollmentCount"]
    .mean()
    .reindex(["High", "Medium", "Low"])
)

print("\nAverage Enrollment by Performance Tier:")
print(tier_enrollment)

plt.figure(figsize=(8, 5))

plt.bar(
    tier_enrollment.index,
    tier_enrollment.values,
    edgecolor="black"
)

plt.title("Average Enrollment by Instructor Performance Tier")
plt.xlabel("Instructor Performance Tier")
plt.ylabel("Average Enrollment Count")

plt.tight_layout()
plt.show()
# Enrollment Influence Ratio

high_enrollment = tier_enrollment["High"]
low_enrollment = tier_enrollment["Low"]

if low_enrollment > 0:
    enrollment_influence_ratio = high_enrollment / low_enrollment
else:
    enrollment_influence_ratio = None

print("\nEnrollment Influence Ratio:")
print(enrollment_influence_ratio)
# Create integrated dataset for rating analysis
final_data = transactions.merge(
    teachers,
    on="TeacherID",
    how="left"
).merge(
    courses,
    on="CourseID",
    how="left"
)
# Rating Consistency Index

rating_consistency = (
    final_data
    .groupby("TeacherID")["CourseRating"]
    .agg(["mean", "std"])
    .reset_index()
)

rating_consistency["RatingConsistencyIndex"] = (
    1 - (rating_consistency["std"] / rating_consistency["mean"])
)

# Add teacher names
rating_consistency = rating_consistency.merge(
    teachers[["TeacherID", "TeacherName"]],
    on="TeacherID",
    how="left"
)

rating_consistency = rating_consistency.sort_values(
    by="RatingConsistencyIndex",
    ascending=False
)

print("\nRating Consistency Index:")
print(
    rating_consistency[
        [
            "TeacherID",
            "TeacherName",
            "mean",
            "std",
            "RatingConsistencyIndex"
        ]
    ].to_string(index=False)
)
# Top 10 Performing Instructors

top_instructors = instructor_leaderboard.sort_values(
    by="TeacherRating",
    ascending=False
).head(10)

print("\nTop 10 Performing Instructors:")
print(
    top_instructors[
        [
            "TeacherName",
            "Expertise",
            "YearsOfExperience",
            "TeacherRating",
            "AverageCourseRating",
            "EnrollmentCount",
            "CourseCount"
        ]
    ].to_string(index=False)
)


# Bottom 10 Performing Instructors

bottom_instructors = instructor_leaderboard.sort_values(
    by="TeacherRating",
    ascending=True
).head(10)

print("\nBottom 10 Performing Instructors:")
print(
    bottom_instructors[
        [
            "TeacherName",
            "Expertise",
            "YearsOfExperience",
            "TeacherRating",
            "AverageCourseRating",
            "EnrollmentCount",
            "CourseCount"
        ]
    ].to_string(index=False)
)
# Top 10 Instructor Leaderboard Chart

top_chart = instructor_leaderboard.sort_values(
    by="TeacherRating",
    ascending=True
).tail(10)

plt.figure(figsize=(10, 6))

plt.barh(
    top_chart["TeacherName"],
    top_chart["TeacherRating"],
    edgecolor="black"
)

plt.title("Top 10 Instructors by Teacher Rating")
plt.xlabel("Teacher Rating")
plt.ylabel("Instructor")

plt.tight_layout()
plt.show()
# Average Course Rating by Instructor Performance Tier

tier_course_rating = (
    final_data
    .merge(
        instructor_leaderboard[["TeacherID", "PerformanceTier"]],
        on="TeacherID",
        how="left"
    )
    .groupby("PerformanceTier")["CourseRating"]
    .mean()
    .reindex(["High", "Medium", "Low"])
)

print("\nAverage Course Rating by Instructor Performance Tier:")
print(tier_course_rating)

plt.figure(figsize=(8, 5))

plt.bar(
    tier_course_rating.index,
    tier_course_rating.values,
    edgecolor="black"
)

plt.title("Average Course Rating by Instructor Performance Tier")
plt.xlabel("Instructor Performance Tier")
plt.ylabel("Average Course Rating")

plt.tight_layout()
plt.show()
# Instructor Performance Summary

average_teacher_rating = teachers["TeacherRating"].mean()
average_course_rating = final_data["CourseRating"].mean()
average_experience = teachers["YearsOfExperience"].mean()
total_enrollments = len(final_data)

tier_counts = instructor_leaderboard["PerformanceTier"].value_counts()

print("\n" + "=" * 50)
print("INSTRUCTOR PERFORMANCE SUMMARY")
print("=" * 50)

print(f"Average Teacher Rating: {average_teacher_rating:.2f}")
print(f"Average Course Rating: {average_course_rating:.2f}")
print(f"Average Teaching Experience: {average_experience:.2f} years")
print(f"Total Enrollments: {total_enrollments}")

print(f"High-rated Instructors: {tier_counts.get('High', 0)}")
print(f"Medium-rated Instructors: {tier_counts.get('Medium', 0)}")
print(f"Low-rated Instructors: {tier_counts.get('Low', 0)}")

print(f"Enrollment Influence Ratio: {enrollment_influence_ratio:.2f}")
print("=" * 50)