import pandas as pd

# Excel file
file_path = "data/EduPro Online Platform.xlsx"

# Load datasets
teachers = pd.read_excel(
    file_path,
    sheet_name="Teachers"
)

courses = pd.read_excel(
    file_path,
    sheet_name="Courses"
)

transactions = pd.read_excel(
    file_path,
    sheet_name="Transactions"
)

print("Dashboard Data Preparation")

print("\nTeachers:", teachers.shape)
print("Courses:", courses.shape)
print("Transactions:", transactions.shape)
# Create integrated dashboard dataset

dashboard_data = (
    transactions
    .merge(
        teachers,
        on="TeacherID",
        how="left"
    )
    .merge(
        courses,
        on="CourseID",
        how="left"
    )
)

print("\nDashboard Dataset Shape:")
print(dashboard_data.shape)

print("\nDashboard Dataset Columns:")
print(dashboard_data.columns.tolist())
# Instructor Leaderboard

instructor_leaderboard = (
    dashboard_data
    .groupby(
        [
            "TeacherID",
            "TeacherName",
            "Expertise",
            "YearsOfExperience"
        ]
    )
    .agg(
        TeacherRating=("TeacherRating", "first"),
        AverageCourseRating=("CourseRating", "mean"),
        EnrollmentCount=("TransactionID", "count")
    )
    .reset_index()
)

instructor_leaderboard = instructor_leaderboard.sort_values(
    by="TeacherRating",
    ascending=False
)

print("\nInstructor Leaderboard:")
print(
    instructor_leaderboard.head(10).to_string(index=False)
)
# Expertise Performance

expertise_dashboard = (
    dashboard_data
    .groupby("Expertise")
    .agg(
        InstructorCount=("TeacherID", "nunique"),
        AverageExperience=("YearsOfExperience", "mean"),
        AverageTeacherRating=("TeacherRating", "mean"),
        AverageCourseRating=("CourseRating", "mean"),
        EnrollmentCount=("TransactionID", "count")
    )
    .reset_index()
    .sort_values(
        by="AverageCourseRating",
        ascending=False
    )
)

print("\nExpertise Performance:")
print(
    expertise_dashboard.to_string(index=False)
)
# Course Category Performance

category_dashboard = (
    dashboard_data
    .groupby("CourseCategory")
    .agg(
        CourseCount=("CourseID", "nunique"),
        AverageCourseRating=("CourseRating", "mean"),
        AverageTeacherRating=("TeacherRating", "mean"),
        EnrollmentCount=("TransactionID", "count")
    )
    .reset_index()
    .sort_values(
        by="AverageCourseRating",
        ascending=False
    )
)

print("\nCourse Category Performance:")
print(
    category_dashboard.to_string(index=False)
)
# Course Level Performance

level_dashboard = (
    dashboard_data
    .groupby("CourseLevel")
    .agg(
        CourseCount=("CourseID", "nunique"),
        AverageCourseRating=("CourseRating", "mean"),
        AverageTeacherRating=("TeacherRating", "mean"),
        EnrollmentCount=("TransactionID", "count")
    )
    .reset_index()
    .sort_values(
        by="AverageCourseRating",
        ascending=False
    )
)

print("\nCourse Level Performance:")
print(
    level_dashboard.to_string(index=False)
)
# Instructor Performance Tier

instructor_dashboard = (
    dashboard_data
    .groupby(
        [
            "TeacherID",
            "TeacherName",
            "Expertise",
            "YearsOfExperience"
        ]
    )
    .agg(
        TeacherRating=("TeacherRating", "first"),
        AverageCourseRating=("CourseRating", "mean"),
        EnrollmentCount=("TransactionID", "count")
    )
    .reset_index()
)

# Create performance tiers
def performance_tier(rating):
    if rating >= 4.5:
        return "High"
    elif rating >= 3.5:
        return "Medium"
    else:
        return "Low"

instructor_dashboard["PerformanceTier"] = (
    instructor_dashboard["TeacherRating"]
    .apply(performance_tier)
)

# Summarize performance tiers
tier_dashboard = (
    instructor_dashboard
    .groupby("PerformanceTier")
    .agg(
        InstructorCount=("TeacherID", "count"),
        AverageTeacherRating=("TeacherRating", "mean"),
        AverageCourseRating=("AverageCourseRating", "mean"),
        AverageEnrollment=("EnrollmentCount", "mean")
    )
    .reindex(["High", "Medium", "Low"])
    .reset_index()
)

print("\nPerformance Tier Summary:")
print(
    tier_dashboard.to_string(index=False)
)
# Save Dashboard Data Tables

instructor_dashboard.to_csv(
    "instructor_dashboard.csv",
    index=False
)

expertise_dashboard.to_csv(
    "expertise_dashboard.csv",
    index=False
)

category_dashboard.to_csv(
    "category_dashboard.csv",
    index=False
)

level_dashboard.to_csv(
    "level_dashboard.csv",
    index=False
)

tier_dashboard.to_csv(
    "tier_dashboard.csv",
    index=False
)

print("\nDashboard data files saved successfully.")