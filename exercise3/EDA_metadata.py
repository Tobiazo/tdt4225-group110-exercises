import csv
import ast

csv_file_path = 'movies/movies_metadata.csv'

unique_companies = set()

with open(csv_file_path, newline='', encoding='utf-8') as csvfile:
    reader = csv.DictReader(csvfile)
    
    for row in reader:
        production_companies_str = row['production_companies']
        
        if production_companies_str:
            try:
                # Convert string to Python object
                companies = ast.literal_eval(production_companies_str)
                
                # Ensure it's a list before iterating
                if isinstance(companies, list):
                    for company in companies:
                        unique_companies.add(company['name'])
            except (ValueError, SyntaxError):
                continue

print("Number of unique production companies:", len(unique_companies))
    