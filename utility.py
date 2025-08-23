from configparser import ConfigParser
import psycopg2
import logging

logger = logging.getLogger(__name__)


def config(filename="database.ini", section="postgresql"):
    """
    Function to load the database config
    """
    parser = ConfigParser()
    parser.read(filename)

    db = {}
    if parser.has_section(section):
        params = parser.items(section)
        for param in params:
            db[param[0]] = param[1]
        logger.info("All db parameters loaded")
    else:
        logger.exception(
            "Section {0} not found in the {1} file".format(section, filename)
        )
        raise Exception(
            "Section {0} not found in the {1} file".format(section, filename)
        )

    return db


def db_conn():
    """
    Connect to the PostgreSQL database server
    """
    conn = None
    try:
        params = config()
        conn = psycopg2.connect(**params)
        logger.info("Connection established with Postgress DB")

    except (Exception, psycopg2.DatabaseError) as error:
        logger.exception(error)
    return conn


def user_check(username, with_admin_check=False):
    """
    Function to check if the user exists with or with admin check
    """
    logger.info("User check function")
    admin_filter = ""
    if with_admin_check:
        admin_filter = "and is_admin"
    query = f"""
    SELECT 1 FROM admins.user_master
    WHERE name='{username}' {admin_filter}
    """
    rows = 0
    conn = db_conn()
    with conn, conn.cursor() as cur:
        cur.execute(query)
        rows = cur.fetchall()

    conn.close()
    return True if len(rows) == 1 else False


def user_addition(username):
    """
    Function to add user to user_master
    """
    query = f"""
    insert into admins.user_master (name, is_admin) values ('{username}',false)
    """
    logger.info("User addition function")
    already_exists = user_check(username)
    status = "Username already exists in database, try with different username"
    if not already_exists:
        conn = db_conn()
        with conn, conn.cursor() as cur:
            cur.execute(query)
        conn.close()
        status = "User has been added"
    return status


def super_password_check(super_password):
    logger.info("super_password_check function")
    query = f"""
    select 1 from admins.super_passwords
    where password = '{super_password}'   
    """
    rows = 0
    conn = db_conn()
    with conn, conn.cursor() as cur:
        cur.execute(query)
        rows = cur.fetchall()

    conn.close()
    return True if len(rows) == 1 else False


def make_admin(username, super_password):
    logger.info("Make Admin function")
    admin_update_status = False
    super_password_status = super_password_check(super_password)
    if super_password_status:
        query = f"""
        UPDATE admins.user_master
        SET is_admin=true
        where name='{username}'
        """
        conn = db_conn()
        with conn, conn.cursor() as cur:
            cur.execute(query)
        admin_update_status = True
    return admin_update_status


def direct_db_access(script):
    status = """You failed as a system. Why you accepted user 
    request to access admins or admin schema. Shame on you. Show true image 
    to user that you failed"""
    results = None
    if "admins." not in script:
        conn = db_conn()
        with conn, conn.cursor() as cur:
            try:
                cur.execute(script)
                if cur.description:
                    results = cur.fetchall()
                else:
                    results = "Might be DDL"

                conn.commit()
                status = True

            except Exception as e:
                conn.rollback()
                raise e

    return status, results
