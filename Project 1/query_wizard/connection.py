import os
import re
import psycopg2
from llama_cpp import Llama

# Set the model path
MODEL_PATH = os.path.expanduser("~/llama2/models/llama-2-7b-chat.Q4_K_M.gguf")

# Ensure model exists
if not os.path.exists(MODEL_PATH):
    raise FileNotFoundError(f"Model file not found: {MODEL_PATH}")

# Connect to PostgreSQL
try:
    conn = psycopg2.connect(
        dbname="query_wizard",
        user="admin",
        password="Rs7JcuTTqfFuEHkWECKoji0GAKQHaSKe",
        host="dpg-cuf3s8ogph6c73fs8400-a.singapore-postgres.render.com",
        port="5432"
    )
    cursor = conn.cursor()
except Exception as e:
    print("Database connection error:", e)
    exit()

# Load Llama 2
llm = Llama(model_path=MODEL_PATH)

def clean_sql_query(query):
    """ Cleans generated SQL query by removing markdown formatting. """
    cleaned_query = re.sub(r"^```sql\n|```$", "", query.strip(), flags=re.MULTILINE).strip()
    return cleaned_query if cleaned_query else None  # Return None if empty

# Function to convert text to SQL
def text_to_sql(text):
    prompt = f"Convert the following text into a SQL query:\n\n{text}\n\nSQL Query:"

    # Generate SQL query using Llama 2
    output = llm(
        prompt, 
        max_tokens=256, 
        stop=["\n\n", ";"], 
        echo=False  # Ensure model returns only the SQL query
    )
    
    # Extract and clean the generated SQL query
    sql_query = output["choices"][0]["text"].strip()
    sql_query = clean_sql_query(sql_query)

    if not sql_query:
        return "Error: Model did not generate a valid SQL query."

    print("\nGenerated SQL Query:\n", sql_query)  # Debugging step

    try:
        cursor.execute(sql_query)
        results = cursor.fetchall()  # Fetch results properly
        return results
    except Exception as e:
        return f"SQL Execution Error: {str(e)}"

# Example query
prompt = "List all tables and schemas in the database."
results = text_to_sql(prompt)
print(results)

# Close the database connection
cursor.close()
conn.close()
