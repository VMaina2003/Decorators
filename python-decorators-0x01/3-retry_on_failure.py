import time
import sqlite3
import functools

#  Decorator to manage DB connection
def with_db_connection(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        conn = sqlite3.connect("users.db")
        try:
            result = func(conn, *args, **kwargs)
        finally:
            conn.close()
        return result
    return wrapper

#  Decorator to retry on failure
def retry_on_failure(retries=3, delay=2):
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            attempts = 0
            while attempts < retries:
                try:
                    return func(*args, **kwargs)   # ✅ run function
                except Exception as e:
                    attempts += 1
                    print(f"[Retry {attempts}/{retries}] Error: {e}")
                    if attempts < retries:
                        time.sleep(delay)          # ⏳ wait before retry
                    else:
                        print("[ERROR] All retries failed.")
                        raise
        return wrapper
    return decorator

@with_db_connection
@retry_on_failure(retries=3, delay=1)
def fetch_users_with_retry(conn):
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users")  # if fails, will retry
    return cursor.fetchall()

# 🔹 Example usage
users = fetch_users_with_retry()
print(users)
