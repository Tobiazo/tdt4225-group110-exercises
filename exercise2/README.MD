# How to Run the Code

## 1. Start Services with Docker Compose

```bash
docker-compose up -d
```

This command starts all required containers in the background as well as initialize the database schema.

## 2. Insert Data

### Install dependencies

run `pip install -r requirements.txt` if necessary

### Insertion

Make sure that the porto raw data is in the /porto directory - or change the filepath in the code. Then run the following command. Keep in mind this process might take several hours. (One run took aproximately 9 hours)

```bash
python porto_data_cleaner.py
```

## 3. Run Data Queries

All task solutions are commented out by default. Go into porto_tasks and down to the main function and uncomment the tasks you want solution for. Keep in mind some solution may take several hours (or days in the case of task 8). Run the tasks with

```bash
python porto_tasks.py
```

## EDA

The code we ran for the EDA can be found in porto_eda.py and porto_data_analyzer
