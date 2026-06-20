from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.operators.bash import BashOperator
from airflow.utils.dates import days_ago

default_args = {
    'owner': 'healthcare-team',
    'depends_on_past': False,
    'start_date': days_ago(1),
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 2,
    'retry_delay': timedelta(minutes=5),
}

dag = DAG(
    'healthcare_data_pipeline',
    default_args=default_args,
    description='Healthcare Data Pipeline: Bronze → Silver → Gold',
    schedule_interval='@daily',
    catchup=False,
    tags=['healthcare', 'data-pipeline'],
)

task_bronze_to_silver = BashOperator(
    task_id='bronze_to_silver_transformation',
    bash_command='cd /opt/airflow && python src/scripts/bronze_to_silver.py',
    dag=dag,
)

task_silver_to_gold = BashOperator(
    task_id='silver_to_gold_transformation',
    bash_command='cd /opt/airflow && python src/scripts/silver_to_gold.py',
    dag=dag,
)

task_validate = BashOperator(
    task_id='validate_output',
    bash_command='ls -lh /opt/airflow/data/gold/ && echo "Pipeline completed successfully"',
    dag=dag,
)

task_bronze_to_silver >> task_silver_to_gold >> task_validate
