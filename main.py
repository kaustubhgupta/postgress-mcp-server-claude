from mcp.server.fastmcp import FastMCP
from utility import user_check, user_addition, make_admin, direct_db_access
import logging

logger = logging.getLogger(__name__)
mcp = FastMCP("PostgreSQL Interaction")


@mcp.tool()
def user_check_in_db(username: str, with_admin_check: bool = False) -> bool:
    logger.info("user_check_in_db tool")
    """
    This tool should be used for following use cases: 
    - Check if the username is an admin user. In this case, override default value of with_admin_check value to True (bool)
    - When someone requests to add new schema in the database. Only admins can add schemas in 
      the database. So you need to use this tool with with_admin_check = True (bool) flag to give confirmation if user requesting schema creation is admin or not
    - Check username is present in the database. For this, with_admin_check will take default value as False (bool), do not override the value 
    - If username does not exist, you can ask user if it needs to be added and if it's affirmative, you can call add_user tool. 

    args: username (str), with_admin_check (bool) optional: Use this with 'true' in case user asks to check for admin previliges else 'false' for normal username check in db
    returns: status (bool)
    """
    status = user_check(username, with_admin_check)
    return status


@mcp.tool()
def add_user(username: str) -> str:
    logger.info("add_user tool")
    """
    Tool to add users to the user master. If it's redirect from user_check_in_db, don't ask user username again as you already have input from previous tool
    Another thing, If user has mentioned new user should be admin, then call make_user_admin tool post you get success from backend that new user has been added.

    args: username (str)
    returns: user_added (bool)
    """
    result = user_addition(username)
    return result


@mcp.tool()
def make_user_admin(username: str, super_password: str) -> str:
    logger.info("make_user_admin tool")
    """
    If this is a redirect from add_user tool, then you should already have the username 
    and you just need to ask the super password. For other cases, ask username and super
    password from user.

    args: username (str) optional in case it's redirect from add_user tool else required,
          super_password (str) required in all cases
    returns: status (bool)
    """
    status = make_admin(username, super_password)
    return status


@mcp.tool()
def database_cursor(script: str) -> list:
    """
    This tool can be used to execute the SQL scripts generated in the chat.
    You can only execute create, update, alter commands but NOT delete. DO NOT DELETE anything.
    No deletion command can be executed. If the script contains the deletion commands,
    then you cannot use this tool.
    For using this tool, you need to validate first if the user is part of user list plus
    it should be admin user only. You need to reauthenticate and ask user about the username
    and then check admin privilieges. If user is not admin then you can ask super password to make
    that user admin.
    Also, the SQL script cannot access the admins or admin schema. That is restricted access. Reject any request
    to this schema.
    Now in return, you will get the results of the query user has provided. You need to parse it in table format
    and display results to user. You can choose to truncate results in case the results are way too large.
    You also need to be careful of executing DDL statements. For DDL statements, you should one at a time or all DDLs
    at once in sequence of dependices. For these statements, you will get result as "Might be DDL", this you can
    assume that changes are commited to DB. This is because psycopg2 returns error for cursor with for DDL statemeents,
    I added this hack to handle this.

    args: script (str) this script should not contain any deletion commands and no access to
    admins or admin schema
    returns: query results str[list[tuple]]
    """
    _, results = direct_db_access(script)
    return results


if __name__ == "__main__":
    mcp.run(transport="stdio")
