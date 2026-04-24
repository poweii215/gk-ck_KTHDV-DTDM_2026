import os
from databricks import sql
from dotenv import load_dotenv

load_dotenv()

def get_conn():
    """Kết nối Databricks với Catalog và Schema mặc định"""
    try:
        conn = sql.connect(
            server_hostname=os.getenv("DATABRICKS_HOST"),
            http_path=os.getenv("DATABRICKS_HTTP_PATH"),
            access_token=os.getenv("DATABRICKS_TOKEN"),
            # BỔ SUNG 2 DÒNG DƯỚI ĐÂY:
            catalog="main",
            schema="default"
        )
        return conn
    except Exception as e:
        raise Exception(f"Failed to connect to Databricks: {str(e)}")

def test_connection():
    try:
        # Sử dụng 'with' để tự động đóng connection sau khi test
        with get_conn() as conn:
            with conn.cursor() as cursor:
                # Test xem có nhìn thấy bảng orders không
                cursor.execute("SHOW TABLES LIKE 'orders'")
                result = cursor.fetchone()
                print(f"Databricks connection successful. Table orders found: {result}")
        return True
    except Exception as e:
        print(f"Databricks connection failed: {str(e)}")
        return False