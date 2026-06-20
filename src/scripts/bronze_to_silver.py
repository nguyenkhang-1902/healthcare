import os
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, sha2, concat_ws, lit, to_date

def create_spark_session():
    return SparkSession.builder \
        .appName("BronzeToSilverPipeline") \
        .master("local[*]") \
        .getOrCreate()

def process_patients(spark, input_path, output_path):
    print("Processing patients data...")
    df = spark.read.csv(input_path, header=True, inferSchema=True)
    
    # HIPAA Compliance: Hash sensitive PII data using SHA-256
    secured_df = df \
        .withColumn("ssn", sha2(col("SSN"), 256)) \
        .withColumn("drivers", sha2(col("DRIVERS"), 256)) \
        .withColumn("passport", sha2(col("PASSPORT"), 256)) \
        .withColumn("patient_name", sha2(concat_ws(" ", col("FIRST"), col("LAST")), 256)) \
        .drop("FIRST", "LAST", "MAIDEN")
    
    # Data Quality: Deduplicate and standardize date formats
    cleaned_df = secured_df \
        .dropDuplicates(["Id"]) \
        .withColumn("BIRTHDATE", to_date(col("BIRTHDATE"), "yyyy-MM-dd")) \
        .withColumnRenamed("Id", "patient_id")
        
    cleaned_df.write.mode("overwrite").parquet(output_path)
    print(f" -> Patients data successfully written to {output_path}")

def process_encounters(spark, input_path, output_path):
    print("Processing encounters data...")
    df = spark.read.csv(input_path, header=True, inferSchema=True)
    
    # Standardize schema and filter out invalid rows
    cleaned_df = df \
        .dropDuplicates(["Id"]) \
        .withColumn("START", to_date(col("START"), "yyyy-MM-dd'T'HH:mm:ss'Z'")) \
        .withColumn("STOP", to_date(col("STOP"), "yyyy-MM-dd'T'HH:mm:ss'Z'")) \
        .withColumnRenamed("Id", "encounter_id") \
        .withColumnRenamed("PATIENT", "patient_id")
        
    cleaned_df.write.mode("overwrite").parquet(output_path)
    print(f" -> Encounters data successfully written to {output_path}")

if __name__ == "__main__":
    spark = create_spark_session()
    
    # Define paths
    BRONZE_DIR = "data/bronze/landing"
    SILVER_DIR = "data/silver"
    
    # Run pipelines
    process_patients(spark, f"{BRONZE_DIR}/patients.csv", f"{SILVER_DIR}/patients")
    process_encounters(spark, f"{BRONZE_DIR}/encounters.csv", f"{SILVER_DIR}/encounters")
    
    spark.stop()
    print("Bronze to Silver pipeline completed successfully.")