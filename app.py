import streamlit as st
import pandas as pd

# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="EduPro Instructor Performance",
    page_icon="🎓",
    layout="wide"
)

# ============================================================
# LOAD DATA
# ============================================================

@st.cache_data
def load_data():
    file_path = "data/EduPro Online Platform.xlsx"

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

    return teachers, courses, transactions, dashboard_data


teachers, courses, transactions, dashboard_data = load_data()

# ============================================================
# TITLE
# ============================================================

st.title("🎓 EduPro Instructor Performance & Course Quality")
st.write(
    "Interactive analysis of instructor performance, "
    "course quality, experience, expertise, and enrollments."
)

st.divider()

# ============================================================
# SIDEBAR FILTERS
# ============================================================

st.sidebar.markdown("## 🎛️ Dashboard Filters")

min_rating = float(dashboard_data["TeacherRating"].min())
max_rating = float(dashboard_data["TeacherRating"].max())

if "expertise_filter" not in st.session_state:
    st.session_state["expertise_filter"] = "All"

if "category_filter" not in st.session_state:
    st.session_state["category_filter"] = "All"

if "level_filter" not in st.session_state:
    st.session_state["level_filter"] = "All"

if "rating_filter" not in st.session_state:
    st.session_state["rating_filter"] = (
        min_rating,
        max_rating
    )


def clear_filters():
    st.session_state["expertise_filter"] = "All"
    st.session_state["category_filter"] = "All"
    st.session_state["level_filter"] = "All"
    st.session_state["rating_filter"] = (
        min_rating,
        max_rating
    )


st.sidebar.button(
    "🔄 Clear All Filters",
    width="stretch",
    on_click=clear_filters
)

st.sidebar.markdown("---")

expertise_options = ["All"] + sorted(
    dashboard_data["Expertise"]
    .dropna()
    .unique()
    .tolist()
)

selected_expertise = st.sidebar.selectbox(
    "👨‍🏫 Instructor Expertise",
    expertise_options,
    key="expertise_filter"
)

category_options = ["All"] + sorted(
    dashboard_data["CourseCategory"]
    .dropna()
    .unique()
    .tolist()
)

selected_category = st.sidebar.selectbox(
    "📚 Course Category",
    category_options,
    key="category_filter"
)

level_options = ["All"] + sorted(
    dashboard_data["CourseLevel"]
    .dropna()
    .unique()
    .tolist()
)

selected_level = st.sidebar.selectbox(
    "📈 Course Level",
    level_options,
    key="level_filter"
)

selected_rating = st.sidebar.slider(
    "⭐ Teacher Rating Range",
    min_value=min_rating,
    max_value=max_rating,
    value=(min_rating, max_rating),
    step=0.1,
    key="rating_filter"
)

# ============================================================
# APPLY FILTERS
# ============================================================

filtered_data = dashboard_data.copy()

if selected_expertise != "All":
    filtered_data = filtered_data[
        filtered_data["Expertise"] == selected_expertise
    ]

if selected_category != "All":
    filtered_data = filtered_data[
        filtered_data["CourseCategory"] == selected_category
    ]

if selected_level != "All":
    filtered_data = filtered_data[
        filtered_data["CourseLevel"] == selected_level
    ]

filtered_data = filtered_data[
    (filtered_data["TeacherRating"] >= selected_rating[0])
    &
    (filtered_data["TeacherRating"] <= selected_rating[1])
]

filtered_instructors = (
    filtered_data[
        [
            "TeacherID",
            "TeacherName",
            "Expertise",
            "YearsOfExperience",
            "TeacherRating"
        ]
    ]
    .drop_duplicates(subset="TeacherID")
)

filtered_courses = (
    filtered_data[
        [
            "CourseID",
            "CourseName",
            "CourseCategory",
            "CourseLevel",
            "CourseRating",
            "Expertise"
        ]
    ]
    .drop_duplicates(subset="CourseID")
)

# ============================================================
# DASHBOARD OVERVIEW / KPIs
# ============================================================

st.header("📊 Dashboard Overview")

if len(filtered_instructors) > 0:
    average_teacher_rating = filtered_instructors["TeacherRating"].mean()
else:
    average_teacher_rating = 0

if len(filtered_courses) > 0:
    average_course_rating = filtered_courses["CourseRating"].mean()
    course_rating_std = filtered_courses["CourseRating"].std()
else:
    average_course_rating = 0
    course_rating_std = 0

if (
    average_course_rating != 0
    and pd.notna(course_rating_std)
):
    rating_consistency_index = (
        1 - (course_rating_std / average_course_rating)
    )
else:
    rating_consistency_index = 0

if len(filtered_instructors) > 1:
    experience_impact_score = (
        filtered_instructors["YearsOfExperience"]
        .corr(filtered_instructors["TeacherRating"])
    )
else:
    experience_impact_score = 0

if pd.isna(experience_impact_score):
    experience_impact_score = 0

instructor_enrollment = (
    filtered_data
    .groupby(
        ["TeacherID", "TeacherRating"]
    )
    .agg(
        EnrollmentCount=(
            "TransactionID",
            "count"
        )
    )
    .reset_index()
)

if len(instructor_enrollment) > 0:
    instructor_enrollment["PerformanceTier"] = pd.cut(
        instructor_enrollment["TeacherRating"],
        bins=[0, 3.5, 4.5, 5.0],
        labels=["Low", "Medium", "High"],
        include_lowest=True
    )

    tier_enrollment = (
        instructor_enrollment
        .groupby(
            "PerformanceTier",
            observed=False
        )["EnrollmentCount"]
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
else:
    enrollment_influence_ratio = 0

kpi1, kpi2, kpi3, kpi4, kpi5 = st.columns(5)

with kpi1:
    st.metric(
        "Average Teacher Rating",
        f"{average_teacher_rating:.2f}"
    )

with kpi2:
    st.metric(
        "Average Course Rating",
        f"{average_course_rating:.2f}"
    )

with kpi3:
    st.metric(
        "Rating Consistency",
        f"{rating_consistency_index:.3f}"
    )

with kpi4:
    st.metric(
        "Experience Impact",
        f"{experience_impact_score:.3f}",
        help="Correlation between Years of Experience and Teacher Rating."
    )

with kpi5:
    st.metric(
        "Enrollment Influence",
        f"{enrollment_influence_ratio:.3f}"
    )

# ============================================================
# FILTER RESULTS
# ============================================================

st.divider()
st.subheader("🔎 Filter Results")

result1, result2, result3 = st.columns(3)

with result1:
    st.metric(
        "Filtered Instructors",
        len(filtered_instructors)
    )

with result2:
    st.metric(
        "Filtered Courses",
        len(filtered_courses)
    )

with result3:
    st.metric(
        "Filtered Transactions",
        len(filtered_data)
    )

# ============================================================
# DATA VALIDATION / MAPPING SUMMARY
# ============================================================

st.divider()
st.header("🔎 Data Validation & Mapping Summary")

validation1, validation2, validation3, validation4 = st.columns(4)

with validation1:
    st.metric(
        "Instructors",
        dashboard_data["TeacherID"].nunique()
    )

with validation2:
    st.metric(
        "Courses",
        dashboard_data["CourseID"].nunique()
    )

with validation3:
    st.metric(
        "Transactions",
        dashboard_data["TransactionID"].nunique()
    )

with validation4:
    st.metric(
        "Mapped Instructor-Courses",
        dashboard_data[
            ["TeacherID", "CourseID"]
        ].drop_duplicates().shape[0]
    )

st.caption(
    "Teachers, Courses, and Transactions were integrated using "
    "TeacherID and CourseID to validate instructor-course mapping."
)

# ============================================================
# FILTERED INSTRUCTOR PREVIEW
# ============================================================

st.divider()
st.subheader("Filtered Instructor Preview")

filtered_preview = (
    filtered_instructors
    .sort_values(
        by="TeacherRating",
        ascending=False
    )
)

st.dataframe(
    filtered_preview,
    width="stretch",
    hide_index=True
)

# ============================================================
# INSTRUCTOR PERFORMANCE LEADERBOARD
# ============================================================

st.divider()
st.header("🏆 Instructor Performance Leaderboard")

leaderboard_size = st.selectbox(
    "Show Instructors",
    [
        "Top 10",
        "Top 20",
        "All Instructors"
    ]
)

teacher_courses = (
    filtered_data[
        [
            "TeacherID",
            "TeacherName",
            "Expertise",
            "YearsOfExperience",
            "TeacherRating",
            "CourseID",
            "CourseRating"
        ]
    ]
    .drop_duplicates(
        subset=["TeacherID", "CourseID"]
    )
)

leaderboard_courses = (
    teacher_courses
    .groupby(
        [
            "TeacherID",
            "TeacherName",
            "Expertise",
            "YearsOfExperience"
        ]
    )
    .agg(
        TeacherRating=(
            "TeacherRating",
            "first"
        ),
        AverageCourseRating=(
            "CourseRating",
            "mean"
        )
    )
    .reset_index()
)

enrollment_counts = (
    filtered_data
    .groupby("TeacherID")
    .size()
    .reset_index(
        name="EnrollmentCount"
    )
)

leaderboard = leaderboard_courses.merge(
    enrollment_counts,
    on="TeacherID",
    how="left"
)

leaderboard["PerformanceTier"] = pd.cut(
    leaderboard["TeacherRating"],
    bins=[0, 3.5, 4.5, 5.0],
    labels=["Low", "Medium", "High"],
    include_lowest=True
)

leaderboard = leaderboard.sort_values(
    by=[
        "TeacherRating",
        "AverageCourseRating"
    ],
    ascending=False
)

leaderboard["TeacherRating"] = (
    leaderboard["TeacherRating"].round(2)
)

leaderboard["AverageCourseRating"] = (
    leaderboard["AverageCourseRating"].round(2)
)

if leaderboard_size == "Top 10":
    leaderboard_display = leaderboard.head(10)
elif leaderboard_size == "Top 20":
    leaderboard_display = leaderboard.head(20)
else:
    leaderboard_display = leaderboard

st.dataframe(
    leaderboard_display,
    width="stretch",
    hide_index=True
)
# ============================================================
# INSTRUCTOR RATING DISTRIBUTION
# ============================================================

st.divider()

st.header("⭐ Instructor Rating Distribution")

if len(filtered_data) > 0:

    rating_distribution = (
        filtered_data[
            [
                "TeacherID",
                "TeacherRating"
            ]
        ]
        .drop_duplicates(subset="TeacherID")
        .dropna()
        .copy()
    )

    rating_distribution["RatingRange"] = pd.cut(
        rating_distribution["TeacherRating"],
        bins=[0, 1, 2, 3, 4, 5],
        labels=[
            "1.0 - 1.9",
            "2.0 - 2.9",
            "3.0 - 3.9",
            "4.0 - 4.9",
            "5.0"
        ],
        include_lowest=True
    )

    rating_chart = (
        rating_distribution
        .groupby(
            "RatingRange",
            observed=False
        )
        .size()
        .reset_index(
            name="InstructorCount"
        )
    )

    rating_chart = rating_chart.set_index("RatingRange")

    st.bar_chart(
        rating_chart["InstructorCount"]
    )

else:

    st.info(
        "No data available for the selected filters."
    )
# ============================================================
# INSTRUCTOR AGE DISTRIBUTION
# ============================================================

st.divider()

st.header("👤 Instructor Age Distribution")

if len(filtered_data) > 0:

    age_distribution = (
        filtered_data[
            [
                "TeacherID",
                "Age"
            ]
        ]
        .drop_duplicates(subset="TeacherID")
        .dropna()
        .groupby("Age")
        .size()
        .reset_index(
            name="InstructorCount"
        )
        .sort_values("Age")
        .set_index("Age")
    )

    st.bar_chart(
        age_distribution["InstructorCount"]
    )

else:

    st.info(
        "No data available for the selected filters."
    )
# ============================================================
# INSTRUCTOR PERFORMANCE BY EXPERTISE
# ============================================================

st.divider()
st.header("📊 Instructor Performance by Expertise")

if len(filtered_instructors) > 0:
    instructor_expertise = (
        filtered_instructors
        .groupby("Expertise")
        .agg(
            AverageTeacherRating=(
                "TeacherRating",
                "mean"
            )
        )
        .reset_index()
        .sort_values(
            by="AverageTeacherRating",
            ascending=False
        )
        .set_index("Expertise")
    )

    st.bar_chart(
        instructor_expertise[
            "AverageTeacherRating"
        ]
    )
else:
    st.info(
        "No data available for the selected filters."
    )

# ============================================================
# INSTRUCTOR EXPERIENCE DISTRIBUTION
# ============================================================

st.divider()
st.header("👨‍🏫 Instructor Experience Distribution")

if len(filtered_data) > 0:
    experience_distribution = (
        filtered_data[
            [
                "TeacherID",
                "YearsOfExperience"
            ]
        ]
        .drop_duplicates(subset="TeacherID")
        .groupby("YearsOfExperience")
        .size()
        .reset_index(name="InstructorCount")
        .sort_values("YearsOfExperience")
        .set_index("YearsOfExperience")
    )

    st.bar_chart(
        experience_distribution[
            "InstructorCount"
        ]
    )
else:
    st.info(
        "No data available for the selected filters."
    )
# ============================================================
# INSTRUCTOR EXPERTISE DISTRIBUTION
# ============================================================

st.divider()

st.header("📚 Instructor Expertise Distribution")

if len(filtered_instructors) > 0:

    expertise_distribution = (
        filtered_instructors[
            [
                "TeacherID",
                "Expertise"
            ]
        ]
        .drop_duplicates(subset="TeacherID")
        .groupby("Expertise")
        .size()
        .reset_index(
            name="InstructorCount"
        )
        .sort_values(
            "InstructorCount",
            ascending=False
        )
        .set_index("Expertise")
    )

    st.bar_chart(
        expertise_distribution[
            "InstructorCount"
        ]
    )

else:

    st.info(
        "No data available for the selected filters."
    )
# ============================================================
# EXPERIENCE VS TEACHER RATING
# ============================================================

st.divider()
st.header("📈 Experience vs Teacher Rating")

if len(filtered_instructors) > 0:
    experience_data = (
        filtered_instructors[
            [
                "YearsOfExperience",
                "TeacherRating"
            ]
        ]
        .dropna()
        .sort_values(by="YearsOfExperience")
    )

    st.scatter_chart(
        experience_data,
        x="YearsOfExperience",
        y="TeacherRating"
    )
else:
    st.info(
        "No data available for the selected filters."
    )

# ============================================================
# EXPERIENCE VS COURSE RATING
# ============================================================

st.divider()
st.header("📈 Experience vs Course Rating")

if len(filtered_courses) > 0:
    experience_course_data = (
        filtered_data[
            [
                "CourseID",
                "YearsOfExperience",
                "CourseRating"
            ]
        ]
        .drop_duplicates(subset="CourseID")
        .dropna()
        .sort_values(by="YearsOfExperience")
    )

    st.scatter_chart(
        experience_course_data,
        x="YearsOfExperience",
        y="CourseRating"
    )
else:
    st.info(
        "No data available for the selected filters."
    )
# ============================================================
# EXPERIENCE GROUPS / DIMINISHING RETURNS
# ============================================================

st.divider()

st.header("📈 Experience Groups & Rating Performance")

if len(filtered_data) > 0:

    experience_groups = (
        filtered_data[
            [
                "TeacherID",
                "YearsOfExperience",
                "TeacherRating",
                "CourseID",
                "CourseRating"
            ]
        ]
        .drop_duplicates(
            subset=["TeacherID", "CourseID"]
        )
        .copy()
    )

    experience_groups["ExperienceGroup"] = pd.cut(
        experience_groups["YearsOfExperience"],
        bins=[-1, 5, 10, 15, float("inf")],
        labels=[
            "0–5 Years",
            "6–10 Years",
            "11–15 Years",
            "16+ Years"
        ]
    )

    experience_summary = (
        experience_groups
        .groupby(
            "ExperienceGroup",
            observed=False
        )
        .agg(
            AverageTeacherRating=(
                "TeacherRating",
                "mean"
            ),
            AverageCourseRating=(
                "CourseRating",
                "mean"
            )
        )
        .reset_index()
    )

    experience_summary[
        "AverageTeacherRating"
    ] = experience_summary[
        "AverageTeacherRating"
    ].round(2)

    experience_summary[
        "AverageCourseRating"
    ] = experience_summary[
        "AverageCourseRating"
    ].round(2)

    st.dataframe(
        experience_summary,
        width="stretch",
        hide_index=True
    )

    st.bar_chart(
        experience_summary.set_index(
            "ExperienceGroup"
        )[
            [
                "AverageTeacherRating",
                "AverageCourseRating"
            ]
        ]
    )

else:

    st.info(
        "No data available for the selected filters."
    )
# ============================================================
# COURSE PERFORMANCE BY CATEGORY
# ============================================================

st.divider()
st.header("📚 Course Performance by Category")

if len(filtered_courses) > 0:
    category_chart = (
        filtered_courses
        .groupby("CourseCategory")
        .agg(
            AverageCourseRating=(
                "CourseRating",
                "mean"
            )
        )
        .reset_index()
        .sort_values(
            by="AverageCourseRating",
            ascending=False
        )
        .set_index("CourseCategory")
    )

    st.bar_chart(
        category_chart[
            "AverageCourseRating"
        ]
    )
else:
    st.info(
        "No data available for the selected filters."
    )

# ============================================================
# COURSE PERFORMANCE BY LEVEL
# ============================================================

st.divider()
st.header("📈 Course Performance by Level")

if len(filtered_courses) > 0:
    level_chart = (
        filtered_courses
        .groupby("CourseLevel")
        .agg(
            AverageCourseRating=(
                "CourseRating",
                "mean"
            )
        )
        .reset_index()
        .sort_values(
            by="AverageCourseRating",
            ascending=False
        )
        .set_index("CourseLevel")
    )

    st.bar_chart(
        level_chart[
            "AverageCourseRating"
        ]
    )
else:
    st.info(
        "No data available for the selected filters."
    )

# ============================================================
# COURSE QUALITY HEATMAP
# ============================================================

st.divider()
st.header("🔥 Course Quality Heatmap")

if len(filtered_courses) > 0:
    heatmap_data = (
        filtered_courses
        .pivot_table(
            index="CourseCategory",
            columns="CourseLevel",
            values="CourseRating",
            aggfunc="mean"
        )
        .round(2)
    )

    def style_missing(value):
        if pd.isna(value):
            return "background-color: lightgray; color: black;"
        return ""

    heatmap_style = (
        heatmap_data.style
        .background_gradient(
            cmap="RdYlGn",
            axis=None,
            vmin=1,
            vmax=5
        )
        .map(style_missing)
        .format(
            "{:.2f}",
            na_rep="N/A"
        )
    )

    st.dataframe(
        heatmap_style,
        width="stretch"
    )
else:
    st.info(
        "No data available for the selected filters."
    )

# ============================================================
# COURSE QUALITY BY INSTRUCTOR EXPERTISE
# ============================================================

st.divider()
st.header("📚 Course Quality by Instructor Expertise")

if len(filtered_courses) > 0:
    course_expertise_chart = (
        filtered_courses
        .groupby("Expertise")
        .agg(
            AverageCourseRating=(
                "CourseRating",
                "mean"
            )
        )
        .reset_index()
        .sort_values(
            by="AverageCourseRating",
            ascending=False
        )
        .set_index("Expertise")
    )

    st.bar_chart(
        course_expertise_chart[
            "AverageCourseRating"
        ]
    )
else:
    st.info(
        "No data available for the selected filters."
    )
# ============================================================
# EXPERTISE GAPS & TRAINING INSIGHTS
# ============================================================

st.divider()

st.header("🎯 Expertise Gaps & Training Insights")

if len(filtered_courses) > 0:

    expertise_insights = (
        filtered_courses[
            [
                "Expertise",
                "CourseRating"
            ]
        ]
        .dropna()
        .groupby("Expertise")
        .agg(
            AverageCourseRating=(
                "CourseRating",
                "mean"
            ),
            CourseCount=(
                "CourseRating",
                "count"
            )
        )
        .reset_index()
    )

    expertise_insights["AverageCourseRating"] = (
        expertise_insights[
            "AverageCourseRating"
        ].round(2)
    )

    platform_average = (
        expertise_insights[
            "AverageCourseRating"
        ].mean()
    )

    expertise_insights["PerformanceGap"] = (
        expertise_insights["AverageCourseRating"]
        - platform_average
    ).round(2)

    expertise_insights["TrainingStatus"] = (
        expertise_insights["PerformanceGap"]
        .apply(
            lambda x:
            "Needs Attention"
            if x < 0
            else "Performing Well"
        )
    )

    expertise_insights = expertise_insights.sort_values(
        by="AverageCourseRating"
    )

    st.dataframe(
        expertise_insights,
        width="stretch",
        hide_index=True
    )

    attention_areas = expertise_insights[
        expertise_insights["TrainingStatus"]
        == "Needs Attention"
    ]

    if len(attention_areas) > 0:

        st.warning(
            "⚠️ Expertise areas below the overall "
            "average course rating may require "
            "additional training or instructional support."
        )

        st.write(
            "Areas needing attention:"
        )

        st.write(
            ", ".join(
                attention_areas["Expertise"].tolist()
            )
        )

    else:

        st.success(
            "✅ All expertise areas are performing "
            "at or above the overall average."
        )

else:

    st.info(
        "No data available for the selected filters."
    )
# ============================================================
# TEACHER RATING VS COURSE RATING
# ============================================================

st.divider()
st.header("🎯 Teacher Rating vs Course Rating")

if len(filtered_data) > 0:
    teacher_course_rating = (
        filtered_data[
            [
                "TeacherRating",
                "CourseRating"
            ]
        ]
        .dropna()
        .drop_duplicates()
    )

    st.scatter_chart(
        teacher_course_rating,
        x="TeacherRating",
        y="CourseRating"
    )
else:
    st.info(
        "No data available for the selected filters."
    )

# ============================================================
# INSTRUCTOR PERFORMANCE BY TIER
# ============================================================

st.divider()
st.header("🏆 Instructor Performance by Tier")

if len(leaderboard) > 0:
    tier_dashboard = (
        leaderboard
        .groupby(
            "PerformanceTier",
            observed=False
        )
        .agg(
            InstructorCount=(
                "TeacherID",
                "nunique"
            ),
            AverageTeacherRating=(
                "TeacherRating",
                "mean"
            ),
            AverageCourseRating=(
                "AverageCourseRating",
                "mean"
            ),
            AverageEnrollment=(
                "EnrollmentCount",
                "mean"
            )
        )
        .reset_index()
    )

    tier_dashboard["AverageTeacherRating"] = (
        tier_dashboard["AverageTeacherRating"].round(2)
    )

    tier_dashboard["AverageCourseRating"] = (
        tier_dashboard["AverageCourseRating"].round(2)
    )

    tier_dashboard["AverageEnrollment"] = (
        tier_dashboard["AverageEnrollment"].round(2)
    )

    st.dataframe(
        tier_dashboard,
        width="stretch",
        hide_index=True
    )
else:
    st.info(
        "No data available for the selected filters."
    )

# ============================================================
# ENROLLMENT VS TEACHER RATING
# ============================================================

st.divider()
st.header("📚 Enrollment vs Teacher Rating")

if len(instructor_enrollment) > 0:
    enrollment_chart = instructor_enrollment[
        [
            "TeacherRating",
            "EnrollmentCount"
        ]
    ].copy()

    st.scatter_chart(
        enrollment_chart,
        x="TeacherRating",
        y="EnrollmentCount"
    )
else:
    st.info(
        "No data available for the selected filters."
    )

# ============================================================
# ENROLLMENT BY PERFORMANCE TIER
# ============================================================

st.divider()
st.header("📊 Enrollment by Performance Tier")

if len(instructor_enrollment) > 0:
    enrollment_tier_chart = (
        instructor_enrollment
        .groupby(
            "PerformanceTier",
            observed=False
        )
        .agg(
            AverageEnrollment=(
                "EnrollmentCount",
                "mean"
            )
        )
        .reset_index()
    )

    enrollment_tier_chart["AverageEnrollment"] = (
        enrollment_tier_chart[
            "AverageEnrollment"
        ].round(2)
    )

    enrollment_tier_chart = (
        enrollment_tier_chart
        .set_index("PerformanceTier")
    )

    st.bar_chart(
        enrollment_tier_chart[
            "AverageEnrollment"
        ]
    )
else:
    st.info(
        "No data available for the selected filters."
    )

# ============================================================
# ENROLLMENT BY COURSE LEVEL
# ============================================================

st.divider()
st.header("📚 Enrollment by Course Level")

if len(filtered_data) > 0:
    enrollment_level_chart = (
        filtered_data
        .groupby("CourseLevel")
        .agg(
            EnrollmentCount=(
                "TransactionID",
                "count"
            )
        )
        .reset_index()
        .set_index("CourseLevel")
    )

    st.bar_chart(
        enrollment_level_chart[
            "EnrollmentCount"
        ]
    )
else:
    st.info(
        "No data available for the selected filters."
    )

# ============================================================
# GENDER VS COURSE LEVEL
# ============================================================

st.divider()
st.header("👥 Gender vs Course Level")

if len(filtered_data) > 0:
    gender_level_data = (
        filtered_data[
            [
                "CourseID",
                "Gender",
                "CourseLevel",
                "CourseRating"
            ]
        ]
        .drop_duplicates(subset="CourseID")
    )

    gender_level_chart = (
        gender_level_data
        .pivot_table(
            index="Gender",
            columns="CourseLevel",
            values="CourseRating",
            aggfunc="mean"
        )
        .round(2)
    )

    st.bar_chart(
        gender_level_chart
    )
else:
    st.info(
        "No data available for the selected filters."
    )

# ============================================================
# FINAL MESSAGE
# ============================================================

st.divider()
st.caption(
    "EduPro Instructor Performance & Course Quality Evaluation "
    "Dashboard | Data-driven instructor and course analysis."
)
