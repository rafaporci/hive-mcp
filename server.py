"""
MCP Server for Math Students Hive Table
Provides tools to query student data from a Hive table running on localhost:10000

Create the Hive table with the following command:

CREATE EXTERNAL TABLE math_students(student_id INT, age INT,
                travel_time STRING,
                study_time STRING, absences INT,
                grade_1 FLOAT, grade_2 FLOAT, final_grade FLOAT)
ROW FORMAT DELIMITED FIELDS TERMINATED BY ','
STORED AS TEXTFILE
LOCATION '/user/students_math_table/'
tblproperties ("skip.header.line.count"="1");

"""

from fastmcp import FastMCP
from pyhive.hive import connect
import json

# Initialize FastMCP server
mcp = FastMCP("math-students-mcp")

# Hive connection configuration
HIVE_HOST = "localhost"
HIVE_PORT = 10000
HIVE_DATABASE = "default"
HIVE_TABLE = "math_students"


def get_hive_connection():
    """Establish connection to Hive server"""
    return connect(
        host=HIVE_HOST,
        port=HIVE_PORT,
        database=HIVE_DATABASE,
    )


def dict_from_cursor(cursor):
    """Convert cursor results to list of dictionaries"""
    columns = [description[0] for description in cursor.description]
    results = []
    for row in cursor.fetchall():
        results.append(dict(zip(columns, row)))
    return results


@mcp.tool(description="Query a specific student record by their unique student ID. Returns all student information including demographics, study metrics, and academic performance.")
def find_students_by_id(student_id: int) -> str:
    """
    Find a specific student by their ID.
    
    Args:
        student_id: The unique identifier of the student to find
        
    Returns:
        A JSON string containing the matching student record with all columns:
        - student_id: Unique identifier
        - age: Student age
        - travel_time: Time spent traveling to school
        - study_time: Time spent studying
        - absences: Number of absences
        - grade_1: First period grade
        - grade_2: Second period grade
        - final_grade: Final grade
        - address_type: Type of address (e.g., urban/rural)
        
    Raises:
        Exception: If no student is found or if database query fails
    """
    try:
        conn = get_hive_connection()
        cursor = conn.cursor()
        
        query = f"""
            SELECT * FROM {HIVE_TABLE}
            WHERE student_id = {student_id}
        """
        
        cursor.execute(query)
        results = dict_from_cursor(cursor)
        cursor.close()
        conn.close()
        
        if not results:
            return json.dumps({"error": f"No student found with id {student_id}"})
        
        return json.dumps(results[0])
    
    except Exception as e:
        return json.dumps({"error": f"Database error: {str(e)}"})


@mcp.tool(description="Retrieve the 20 students with the most absences, ranked in descending order. Useful for identifying students with attendance issues who may need intervention or support.")
def list_students_by_absences() -> str:
    """
    List the top 20 students with the highest number of absences.
    
    Returns a JSON string containing an array of student records sorted by absences
    in descending order (highest absences first). Each record includes:
    - student_id: Unique identifier
    - age: Student age
    - travel_time: Time spent traveling to school
    - study_time: Time spent studying
    - absences: Number of absences
    - grade_1: First period grade
    - grade_2: Second period grade
    - final_grade: Final grade
    - address_type: Type of address (e.g., urban/rural)
    
    Returns:
        A JSON string containing a list of up to 20 student records
        
    Raises:
        Exception: If database query fails
    """
    try:
        conn = get_hive_connection()
        cursor = conn.cursor()
        
        query = f"""
            SELECT * FROM {HIVE_TABLE}
            ORDER BY absences DESC
            LIMIT 20
        """
        
        cursor.execute(query)
        results = dict_from_cursor(cursor)
        cursor.close()
        conn.close()
        
        return json.dumps(results)
    
    except Exception as e:
        return json.dumps({"error": f"Database error: {str(e)}"})

@mcp.tool(description="Retrieve the top 20 performing students based on final grades, ranked in descending order. Useful for identifying high achievers, scholarship candidates, or students for advanced programs.")
def list_students_by_final_grade() -> str:
    """
    List the top 20 students with the highest final grades.
    
    Returns a JSON string containing an array of student records sorted by final_grade
    in descending order (highest grades first). Each record includes:
    - student_id: Unique identifier
    - age: Student age
    - travel_time: Time spent traveling to school
    - study_time: Time spent studying
    - absences: Number of absences
    - grade_1: First period grade
    - grade_2: Second period grade
    - final_grade: Final grade
    - address_type: Type of address (e.g., urban/rural)
    
    Returns:
        A JSON string containing a list of up to 20 student records
        
    Raises:
        Exception: If database query fails
    """
    try:
        conn = get_hive_connection()
        cursor = conn.cursor()
        
        query = f"""
            SELECT * FROM {HIVE_TABLE}
            ORDER BY final_grade DESC
            LIMIT 20
        """
        
        cursor.execute(query)
        results = dict_from_cursor(cursor)
        cursor.close()
        conn.close()
        
        return json.dumps(results)
    
    except Exception as e:
        return json.dumps({"error": f"Database error: {str(e)}"})


if __name__ == "__main__":
    mcp.run(transport="http", host="127.0.0.1", port=8000)
    