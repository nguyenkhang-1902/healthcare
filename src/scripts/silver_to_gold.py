from pyspark.sql import SparkSession
from pyspark.sql.functions import col, count, sum as _sum, datediff, current_date, when, floor

def create_spark_session():
    return SparkSession.builder \
        .appName("SilverToGoldPipeline") \
        .master("local[*]") \
        .getOrCreate()

def build_feature_store(spark, patients_path, encounters_path, output_path):
    print("Loading Silver data (Patients & Encounters)...")
    patients_df = spark.read.parquet(patients_path)
    encounters_df = spark.read.parquet(encounters_path)

    print("Aggregating clinical histories...")
    # Group by patient to calculate total visits and costs
    encounters_agg = encounters_df.groupBy("patient_id").agg(
        count("encounter_id").alias("total_visits"),
        _sum("BASE_ENCOUNTER_COST").alias("total_cost")
    )

    print("Engineering features for ML Model...")
    # Join tables
    feature_store_df = patients_df.join(encounters_agg, on="patient_id", how="left")

    # 1. Handle missing values for patients with no visits
    feature_store_df = feature_store_df.fillna({"total_visits": 0, "total_cost": 0.0})
    
    # 2. Calculate numerical Age
    feature_store_df = feature_store_df.withColumn(
        "age", floor(datediff(current_date(), col("BIRTHDATE")) / 365.25)
    )
    
    # 3. Create ML Target Label: 1 if patient has multiple visits (Readmission), else 0
    feature_store_df = feature_store_df.withColumn(
        "target_readmission", when(col("total_visits") > 1, 1).otherwise(0)
    )

    # 4. Select final columns
    final_df = feature_store_df.select(
        "patient_id", "GENDER", "age", "total_visits", "total_cost", "target_readmission"
    )

    print(f"Saving final Data Mart to {output_path}...")
    final_df.write.mode("overwrite").parquet(output_path)
    
    print("Feature Store successfully built. Sample Preview:")
    final_df.show(5)

if __name__ == "__main__":
    spark = create_spark_session()
    
    SILVER_DIR = "data/silver"
    GOLD_DIR = "data/gold"
    
    build_feature_store(
        spark, 
        f"{SILVER_DIR}/patients", 
        f"{SILVER_DIR}/encounters", 
        f"{GOLD_DIR}/feature_store"
    )
    
    spark.stop()
    print("Silver to Gold pipeline completed successfully.")