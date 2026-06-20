import os
import io
import zipfile
import urllib.request
import shutil

# Sử dụng direct link cố định chứa sẵn thư mục 'csv' của tổ chức Synthea
SYNTHEA_URL = "https://synthetichealth.github.io/synthea-sample-data/downloads/synthea_sample_data_csv_apr2020.zip"
LANDING_DIR = "data/bronze/landing"
TEMP_ZIP_DIR = "data/bronze/temp_extracted"

print("Downloading Synthea dataset (approx 8.5MB)...")

try:
    os.makedirs(LANDING_DIR, exist_ok=True)
    
    with urllib.request.urlopen(SYNTHEA_URL) as response:
        zip_data = response.read()
    
    with zipfile.ZipFile(io.BytesIO(zip_data)) as z:
        z.extractall(TEMP_ZIP_DIR)
    
    # Gói zip này giải nén ra sẽ có thư mục tên là 'csv'
    source_csv_dir = os.path.join(TEMP_ZIP_DIR, "csv")
    target_files = ["patients.csv", "encounters.csv", "conditions.csv", "procedures.csv", "organizations.csv"]
    
    print("Moving target CSV files to landing directory...")
    for file_name in target_files:
        source_file = os.path.join(source_csv_dir, file_name)
        target_file = os.path.join(LANDING_DIR, file_name)
        
        if os.path.exists(source_file):
            shutil.move(source_file, target_file)
            print(f" -> Moved: {file_name}")

    print("Cleaning up temporary directories...")
    shutil.rmtree(TEMP_ZIP_DIR)
    print("Success! Healthcare data is ready in Bronze/Landing layer.")

except Exception as e:
    print(f"Error occurred during data ingestion: {e}")
    if os.path.exists(TEMP_ZIP_DIR):
        shutil.rmtree(TEMP_ZIP_DIR)