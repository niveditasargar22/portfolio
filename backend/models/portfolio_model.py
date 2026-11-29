from contextlib import contextmanager

from psycopg2.extras import Json, RealDictCursor
from werkzeug.security import generate_password_hash

from config.database import get_connection


@contextmanager
def database_cursor():
    connection = get_connection()
    try:
        with connection:
            with connection.cursor(cursor_factory=RealDictCursor) as cursor:
                yield cursor
    finally:
        connection.close()


def initialize_database():
    defaults = {
        "home": {
            "availability": "Available for opportunities",
            "headline": "Building digital products that make a difference.",
            "subheadline": "Associate Developer focused on full-stack development and data-driven solutions.",
        },
        "about": {
            "title": "A bit about who I am.",
            "body": (
                "I am an Associate Developer at NEC Software Solutions with a Bachelor's degree in Information Technology.\n\n"
                "I specialize in Full Stack Development, Data Analytics, and Business Intelligence, with hands-on expertise in Java, Python, React.js, Spring Boot, SQL, PostgreSQL, Snowflake, Power BI, and SAP BusinessObjects.\n\n"
                "I have worked on diverse projects across E-commerce, Banking, and Job Portal domains, developing full-stack applications and data-driven solutions. I am passionate about building scalable, efficient, and user-centric applications while continuously exploring emerging technologies and enhancing my technical expertise."
            ),
        },
        "skills": {
            "title": "Skills & capabilities",
            "subtitle": "Tools and technologies I use to turn ideas into reliable digital solutions.",
        },
        "projects": {
            "title": "Featured projects",
            "subtitle": "Selected work across full-stack development and analytics.",
        },
        "contact": {
            "title": "Let's build something great.",
            "message": "Have a project, opportunity, or idea in mind? I'd love to hear about it.",
            "email": "your.email@example.com",
            "linkedin": "https://www.linkedin.com/",
            "github": "https://github.com/",
        },
    }

    with database_cursor() as cursor:
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS portfolio_content (
                section TEXT PRIMARY KEY,
                content JSONB NOT NULL
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS portfolio_projects (
                id SERIAL PRIMARY KEY,
                title TEXT NOT NULL,
                category TEXT NOT NULL,
                description TEXT NOT NULL,
                image_url TEXT NOT NULL DEFAULT '',
                project_url TEXT NOT NULL DEFAULT '',
                tags JSONB NOT NULL DEFAULT '[]'::jsonb,
                position INTEGER NOT NULL DEFAULT 0
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS portfolio_skills (
                id SERIAL PRIMARY KEY,
                category TEXT NOT NULL,
                name TEXT NOT NULL,
                position INTEGER NOT NULL DEFAULT 0,
                UNIQUE (category, name)
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS admin_users (
                username TEXT PRIMARY KEY,
                password_hash TEXT NOT NULL,
                created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
            )
            """
        )
        cursor.execute(
            """
            ALTER TABLE admin_users
            ADD COLUMN IF NOT EXISTS auth_version INTEGER NOT NULL DEFAULT 0
            """
        )
        for section, content in defaults.items():
            cursor.execute(
                """
                INSERT INTO portfolio_content (section, content)
                VALUES (%s, %s)
                ON CONFLICT (section) DO NOTHING
                """,
                (section, Json(content)),
            )
        cursor.execute("SELECT COUNT(*) AS count FROM portfolio_projects")
        if cursor.fetchone()["count"] == 0:
            projects = [
                (
                    "Full-Stack Store",
                    "E-commerce",
                    "A complete shopping experience with product discovery, secure checkout, and an intuitive admin dashboard.",
                    "https://images.unsplash.com/photo-1556742049-0cfed4f6a45d?auto=format&fit=crop&w=1200&q=85",
                    "",
                    ["React", "Spring Boot", "PostgreSQL"],
                    0,
                ),
                (
                    "Financial Intelligence",
                    "Banking",
                    "A data-driven banking solution for reporting, trend analysis, and clear operational insights.",
                    "https://images.unsplash.com/photo-1551288049-bebda4e38f71?auto=format&fit=crop&w=1200&q=85",
                    "",
                    ["Power BI", "SQL", "Snowflake"],
                    1,
                ),
                (
                    "Career Connect",
                    "Job Portal",
                    "A responsive job platform connecting candidates and recruiters through streamlined applications and profiles.",
                    "https://images.unsplash.com/photo-1521737711867-e3b97375f902?auto=format&fit=crop&w=1200&q=85",
                    "",
                    ["React", "Java", "REST APIs"],
                    2,
                ),
            ]
            for project in projects:
                cursor.execute(
                    """
                    INSERT INTO portfolio_projects
                        (title, category, description, image_url, project_url, tags, position)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                    """,
                    (*project[:5], Json(project[5]), project[6]),
                )

        cursor.execute("SELECT COUNT(*) AS count FROM portfolio_skills")
        if cursor.fetchone()["count"] == 0:
            skills = [
                ("Frontend", "React.js"),
                ("Frontend", "JavaScript"),
                ("Frontend", "HTML"),
                ("Frontend", "CSS"),
                ("Backend", "Java"),
                ("Backend", "Python"),
                ("Backend", "Spring Boot"),
                ("Backend", "REST APIs"),
                ("Data & BI", "SQL"),
                ("Data & BI", "PostgreSQL"),
                ("Data & BI", "Snowflake"),
                ("Data & BI", "Power BI"),
                ("Data & BI", "SAP BusinessObjects"),
            ]
            for position, (category, name) in enumerate(skills):
                cursor.execute(
                    """
                    INSERT INTO portfolio_skills (category, name, position)
                    VALUES (%s, %s, %s)
                    ON CONFLICT (category, name) DO NOTHING
                    """,
                    (category, name, position),
                )


def get_admin_password_hash(username):
    with database_cursor() as cursor:
        cursor.execute(
            "SELECT password_hash FROM admin_users WHERE username = %s",
            (username,),
        )
        row = cursor.fetchone()
    return row["password_hash"] if row else None


def get_admin_user(username):
    with database_cursor() as cursor:
        cursor.execute(
            "SELECT password_hash, auth_version FROM admin_users WHERE username = %s",
            (username,),
        )
        return cursor.fetchone()


def get_admin_auth_version(username):
    with database_cursor() as cursor:
        cursor.execute(
            "SELECT auth_version FROM admin_users WHERE username = %s",
            (username,),
        )
        row = cursor.fetchone()
    return row["auth_version"] if row else None


def reset_admin_password(username, password):
    with database_cursor() as cursor:
        cursor.execute(
            """
            SELECT username FROM admin_users
            WHERE username = %s
            FOR UPDATE
            """,
            (username,),
        )
        row = cursor.fetchone()
        if row is None:
            return False
        password_hash = generate_password_hash(password)
        cursor.execute(
            """
            UPDATE admin_users
            SET password_hash = %s, auth_version = auth_version + 1
            WHERE username = %s
            """,
            (password_hash, username),
        )
        if cursor.rowcount != 1:
            return False
    return True


def upsert_admin_user(username, password_hash):
    with database_cursor() as cursor:
        cursor.execute(
            """
            INSERT INTO admin_users (username, password_hash)
            VALUES (%s, %s)
            ON CONFLICT (username) DO UPDATE
            SET password_hash = EXCLUDED.password_hash,
                auth_version = admin_users.auth_version + 1
            """,
            (username, password_hash),
        )


def get_portfolio():
    with database_cursor() as cursor:
        cursor.execute("SELECT section, content FROM portfolio_content")
        content = {row["section"]: row["content"] for row in cursor.fetchall()}
        cursor.execute(
            """
            SELECT id, title, category, description, image_url, project_url, tags, position
            FROM portfolio_projects ORDER BY position, id
            """
        )
        projects = cursor.fetchall()
        cursor.execute(
            """
            SELECT id, category, name, position FROM portfolio_skills
            ORDER BY position, id
            """
        )
        skills = cursor.fetchall()
    return {"content": content, "projects": projects, "skills": skills}


def save_content(content):
    with database_cursor() as cursor:
        for section, values in content.items():
            cursor.execute(
                """
                INSERT INTO portfolio_content (section, content) VALUES (%s, %s)
                ON CONFLICT (section) DO UPDATE SET content = EXCLUDED.content
                """,
                (section, Json(values)),
            )


def create_project(project):
    with database_cursor() as cursor:
        cursor.execute(
            """
            INSERT INTO portfolio_projects
                (title, category, description, image_url, project_url, tags, position)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            RETURNING id, title, category, description, image_url, project_url, tags, position
            """,
            (
                project["title"],
                project["category"],
                project["description"],
                project["image_url"],
                project["project_url"],
                Json(project["tags"]),
                project["position"],
            ),
        )
        return cursor.fetchone()


def update_project(project_id, project):
    with database_cursor() as cursor:
        cursor.execute(
            """
            UPDATE portfolio_projects
            SET title = %s, category = %s, description = %s, image_url = %s,
                project_url = %s, tags = %s, position = %s
            WHERE id = %s
            RETURNING id, title, category, description, image_url, project_url, tags, position
            """,
            (
                project["title"],
                project["category"],
                project["description"],
                project["image_url"],
                project["project_url"],
                Json(project["tags"]),
                project["position"],
                project_id,
            ),
        )
        return cursor.fetchone()


def delete_project(project_id):
    with database_cursor() as cursor:
        cursor.execute("DELETE FROM portfolio_projects WHERE id = %s", (project_id,))
        return cursor.rowcount > 0


def create_skill(skill):
    with database_cursor() as cursor:
        cursor.execute(
            """
            INSERT INTO portfolio_skills (category, name, position)
            VALUES (%s, %s, %s)
            RETURNING id, category, name, position
            """,
            (skill["category"], skill["name"], skill["position"]),
        )
        return cursor.fetchone()


def update_skill(skill_id, skill):
    with database_cursor() as cursor:
        cursor.execute(
            """
            UPDATE portfolio_skills SET category = %s, name = %s, position = %s
            WHERE id = %s
            RETURNING id, category, name, position
            """,
            (skill["category"], skill["name"], skill["position"], skill_id),
        )
        return cursor.fetchone()


def delete_skill(skill_id):
    with database_cursor() as cursor:
        cursor.execute("DELETE FROM portfolio_skills WHERE id = %s", (skill_id,))
        return cursor.rowcount > 0
