import sys
import socketserver

# Monkey-patch UnixStreamServer for Windows compatibility (SPARK-54745)
if sys.platform == "win32" and not hasattr(socketserver, "UnixStreamServer"):
    class DummyUnixStreamServer:
        def __init__(self, *args, **kwargs):
            pass
    socketserver.UnixStreamServer = DummyUnixStreamServer

from pyspark.sql import SparkSession

print("Starting Spark verification process...")

try:
    spark = SparkSession.builder \
        .appName("SparkValidation") \
        .master("local[*]") \
        .getOrCreate()
    
    data = [("Apache Spark is successfully configured!",)]
    df = spark.createDataFrame(data, ["Status"])
    df.show(truncate=False)
    
    spark.stop()
    print("Success! Environment is ready for Big Data processing.")

except Exception as e:
    print(f"Verification failed. Error details: {e}")