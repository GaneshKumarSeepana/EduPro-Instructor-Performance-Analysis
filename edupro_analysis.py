import pandas as pd

print("Libraries imported successfully")

file_path = "data/EduPro Online Platform.xlsx"

excel_file = pd.ExcelFile(file_path)

print("Excel file loaded successfully")
print("Sheets:", excel_file.sheet_names)
users = pd.read_excel(file_path, sheet_name="Users")
teachers = pd.read_excel(file_path, sheet_name="Teachers")
courses = pd.read_excel(file_path, sheet_name="Courses")
transactions = pd.read_excel(file_path, sheet_name="Transactions")

print("\nDataset Dimensions:")
print("Users:", users.shape)
print("Teachers:", teachers.shape)
print("Courses:", courses.shape)
print("Transactions:", transactions.shape)
print("\nDuplicate Records:")
print("Users:", users.duplicated().sum())
print("Teachers:", teachers.duplicated().sum())
print("Courses:", courses.duplicated().sum())
print("Transactions:", transactions.duplicated().sum())
print("\nData Types:")

print("\nUsers:")
print(users.dtypes)

print("\nTeachers:")
print(teachers.dtypes)

print("\nCourses:")
print(courses.dtypes)

print("\nTransactions:")
print(transactions.dtypes)
print("\nValue Validation:")

print("\nTeacher Rating:")
print("Minimum:", teachers["TeacherRating"].min())
print("Maximum:", teachers["TeacherRating"].max())

print("\nCourse Rating:")
print("Minimum:", courses["CourseRating"].min())
print("Maximum:", courses["CourseRating"].max())

print("\nTeacher Age:")
print("Minimum:", teachers["Age"].min())
print("Maximum:", teachers["Age"].max())

print("\nYears of Experience:")
print("Minimum:", teachers["YearsOfExperience"].min())
print("Maximum:", teachers["YearsOfExperience"].max())

print("\nCourse Price:")
print("Minimum:", courses["CoursePrice"].min())
print("Maximum:", courses["CoursePrice"].max())

print("\nCourse Duration:")
print("Minimum:", courses["CourseDuration"].min())
print("Maximum:", courses["CourseDuration"].max())

print("\nTransaction Amount:")
print("Minimum:", transactions["Amount"].min())
print("Maximum:", transactions["Amount"].max())
print("\nID Relationship Validation:")

invalid_teacher_ids = transactions[
    ~transactions["TeacherID"].isin(teachers["TeacherID"])
]

invalid_course_ids = transactions[
    ~transactions["CourseID"].isin(courses["CourseID"])
]

print("Invalid TeacherIDs:", len(invalid_teacher_ids))
print("Invalid CourseIDs:", len(invalid_course_ids))
print("\nUnique ID Validation:")

print("Users - Unique UserIDs:", users["UserID"].nunique())
print("Teachers - Unique TeacherIDs:", teachers["TeacherID"].nunique())
print("Courses - Unique CourseIDs:", courses["CourseID"].nunique())
print("Transactions - Unique TransactionIDs:", transactions["TransactionID"].nunique())

print("\nTotal Records:")
print("Users:", len(users))
print("Teachers:", len(teachers))
print("Courses:", len(courses))
print("Transactions:", len(transactions))
print("\nCategorical Value Check:")

print("\nTeacher Gender:")
print(teachers["Gender"].unique())

print("\nTeacher Expertise:")
print(teachers["Expertise"].unique())

print("\nCourse Category:")
print(courses["CourseCategory"].unique())

print("\nCourse Type:")
print(courses["CourseType"].unique())

print("\nCourse Level:")
print(courses["CourseLevel"].unique())

print("\nPayment Method:")
print(transactions["PaymentMethod"].unique())
print("\nStep 3 - Data Integration")

# Merge Transactions with Teachers
transaction_teacher = transactions.merge(
    teachers,
    on="TeacherID",
    how="left"
)

print("Transactions + Teachers:", transaction_teacher.shape)
# Merge with Courses
final_data = transaction_teacher.merge(
    courses,
    on="CourseID",
    how="left"
)

print("Final integrated dataset:", final_data.shape)
print("\nFinal Dataset Null Check:")

print(final_data.isnull().sum())
print("\nFinal Dataset Columns:")
print(final_data.columns.tolist())

print("\nFirst 5 Records:")
print(final_data.head())
print("\nFinal Integration Summary:")

print("Total transactions:", len(final_data))
print("Unique teachers:", final_data["TeacherID"].nunique())
print("Unique courses:", final_data["CourseID"].nunique())
print("Unique users:", final_data["UserID"].nunique())

print("\nTeacher Rating Average:", final_data["TeacherRating"].mean())
print("Course Rating Average:", final_data["CourseRating"].mean())
print("\nStep 4 - Exploratory Data Analysis")

print("\nDescriptive Statistics - Teachers:")
print(teachers[[
    "Age",
    "YearsOfExperience",
    "TeacherRating"
]].describe())

print("\nDescriptive Statistics - Courses:")
print(courses[[
    "CoursePrice",
    "CourseDuration",
    "CourseRating"
]].describe())

print("\nDescriptive Statistics - Transactions:")
print(transactions[[
    "Amount"
]].describe())
import matplotlib.pyplot as plt

# Instructor Rating Distribution
plt.figure(figsize=(8, 5))
plt.hist(teachers["TeacherRating"], bins=10, edgecolor="black")

plt.title("Distribution of Instructor Ratings")
plt.xlabel("Teacher Rating")
plt.ylabel("Number of Instructors")

plt.tight_layout()
plt.show()
# Course Rating Distribution
plt.figure(figsize=(8, 5))
plt.hist(courses["CourseRating"], bins=10, edgecolor="black")

plt.title("Distribution of Course Ratings")
plt.xlabel("Course Rating")
plt.ylabel("Number of Courses")

plt.tight_layout()
plt.show()
# Experience vs Teacher Rating
plt.figure(figsize=(8, 5))

plt.scatter(
    teachers["YearsOfExperience"],
    teachers["TeacherRating"]
)

plt.title("Teaching Experience vs Instructor Rating")
plt.xlabel("Years of Experience")
plt.ylabel("Teacher Rating")

plt.tight_layout()
plt.show()
# Correlation between experience and teacher rating
experience_rating_corr = teachers["YearsOfExperience"].corr(
    teachers["TeacherRating"]
)

print("\nExperience vs Teacher Rating Correlation:")
print(experience_rating_corr)
# Teacher Rating vs Course Rating
plt.figure(figsize=(8, 5))

plt.scatter(
    final_data["TeacherRating"],
    final_data["CourseRating"]
)

plt.title("Instructor Rating vs Course Rating")
plt.xlabel("Teacher Rating")
plt.ylabel("Course Rating")

plt.tight_layout()
plt.show()
# Correlation between Teacher Rating and Course Rating
teacher_course_corr = final_data["TeacherRating"].corr(
    final_data["CourseRating"]
)

print("\nTeacher Rating vs Course Rating Correlation:")
print(teacher_course_corr)
# Average Course Rating by Category
category_rating = courses.groupby("CourseCategory")["CourseRating"].mean().sort_values(ascending=False)

plt.figure(figsize=(9, 5))

plt.bar(category_rating.index, category_rating.values, edgecolor="black")

plt.title("Average Course Rating by Category")
plt.xlabel("Course Category")
plt.ylabel("Average Course Rating")

plt.xticks(rotation=45, ha="right")

plt.tight_layout()
plt.show()
# Average Course Rating by Course Level
level_rating = courses.groupby("CourseLevel")["CourseRating"].mean().sort_values(ascending=False)

print("\nAverage Course Rating by Course Level:")
print(level_rating)

plt.figure(figsize=(8, 5))

plt.bar(level_rating.index, level_rating.values, edgecolor="black")

plt.title("Average Course Rating by Course Level")
plt.xlabel("Course Level")
plt.ylabel("Average Course Rating")

plt.tight_layout()
plt.show()
# Average Course Rating by Instructor Expertise
expertise_rating = (
    final_data.groupby("Expertise")["CourseRating"]
    .mean()
    .sort_values(ascending=False)
)

print("\nAverage Course Rating by Instructor Expertise:")
print(expertise_rating)

plt.figure(figsize=(10, 5))

plt.bar(
    expertise_rating.index,
    expertise_rating.values,
    edgecolor="black"
)

plt.title("Average Course Rating by Instructor Expertise")
plt.xlabel("Instructor Expertise")
plt.ylabel("Average Course Rating")

plt.xticks(rotation=45, ha="right")

plt.tight_layout()
plt.show()
# Gender vs Course Level - Average Course Rating
gender_level_rating = (
    final_data.groupby(["Gender", "CourseLevel"])["CourseRating"]
    .mean()
    .unstack()
)

print("\nAverage Course Rating by Gender and Course Level:")
print(gender_level_rating)

gender_level_rating.plot(
    kind="bar",
    figsize=(9, 5),
    edgecolor="black"
)

plt.title("Average Course Rating by Gender and Course Level")
plt.xlabel("Instructor Gender")
plt.ylabel("Average Course Rating")
plt.xticks(rotation=0)

plt.tight_layout()
plt.show()