import pandas as pd

# Load Excel file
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

print("KPI Analysis")

print("\nTeachers:", teachers.shape)
print("Courses:", courses.shape)
print("Transactions:", transactions.shape)
# Create integrated dataset

final_data = (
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

print("\nIntegrated Dataset:")
print(final_data.shape)

print("\nIntegrated Dataset Columns:")
print(final_data.columns.tolist())
# KPI 1 - Average Teacher Rating

average_teacher_rating = teachers["TeacherRating"].mean()

print("\nKPI 1 - Average Teacher Rating:")
print(f"{average_teacher_rating:.2f}")
# KPI 2 - Average Course Rating

average_course_rating = courses["CourseRating"].mean()

print("\nKPI 2 - Average Course Rating:")
print(f"{average_course_rating:.2f}")
# KPI 3 - Rating Consistency Index

course_rating_mean = courses["CourseRating"].mean()
course_rating_std = courses["CourseRating"].std()

rating_consistency_index = (
    1 - (course_rating_std / course_rating_mean)
)

print("\nKPI 3 - Rating Consistency Index:")
print(f"{rating_consistency_index:.3f}")
# KPI 4 - Experience Impact Score

experience_impact_score = teachers[
    "YearsOfExperience"
].corr(
    teachers["TeacherRating"]
)

print("\nKPI 4 - Experience Impact Score:")
print(f"{experience_impact_score:.3f}")
# KPI 5 - Enrollment Influence Ratio

instructor_enrollment = (
    final_data
    .groupby("TeacherID")
    .agg(
        TeacherRating=("TeacherRating", "first"),
        EnrollmentCount=("TransactionID", "count")
    )
    .reset_index()
)

# Create performance tiers
instructor_enrollment["PerformanceTier"] = pd.cut(
    instructor_enrollment["TeacherRating"],
    bins=[0, 3.5, 4.5, 5.0],
    labels=["Low", "Medium", "High"],
    include_lowest=True
)

tier_enrollment = (
    instructor_enrollment
    .groupby("PerformanceTier", observed=False)["EnrollmentCount"]
    .mean()
)

high_enrollment = tier_enrollment.get("High", 0)
low_enrollment = tier_enrollment.get("Low", 0)

if low_enrollment > 0:
    enrollment_influence_ratio = (
        high_enrollment / low_enrollment
    )
else:
    enrollment_influence_ratio = 0

print("\nKPI 5 - Enrollment Influence Ratio:")
print(f"{enrollment_influence_ratio:.3f}")
# Final KPI Table

kpi_table = pd.DataFrame({
    "KPI": [
        "Average Teacher Rating",
        "Average Course Rating",
        "Rating Consistency Index",
        "Experience Impact Score",
        "Enrollment Influence Ratio"
    ],
    "Value": [
        average_teacher_rating,
        average_course_rating,
        rating_consistency_index,
        experience_impact_score,
        enrollment_influence_ratio
    ]
})

print("\n" + "=" * 50)
print("FINAL KPI TABLE")
print("=" * 50)

print(kpi_table.to_string(index=False))

print("=" * 50)
# Save KPI Table

kpi_table.to_csv(
    "kpi_summary.csv",
    index=False
)

print("\nKPI table saved as kpi_summary.csv")