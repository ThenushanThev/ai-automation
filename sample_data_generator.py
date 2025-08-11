import pandas as pd
import numpy as np
import sqlite3
from datetime import datetime, timedelta
import json
import random

class SampleDataGenerator:
    """Generate realistic sample business data for testing"""
    
    def __init__(self):
        self.start_date = datetime(2024, 1, 1)
        self.end_date = datetime(2024, 12, 31)
        
    def generate_sales_data(self, num_records=1000):
        """Generate sample sales transaction data"""
        np.random.seed(42)
        
        # Product categories and their typical price ranges
        products = {
            'Electronics': {'min_price': 100, 'max_price': 2000, 'avg_units': 2},
            'Clothing': {'min_price': 20, 'max_price': 200, 'avg_units': 3},
            'Home & Garden': {'min_price': 30, 'max_price': 500, 'avg_units': 2},
            'Books': {'min_price': 10, 'max_price': 50, 'avg_units': 1},
            'Sports': {'min_price': 25, 'max_price': 300, 'avg_units': 2},
            'Health & Beauty': {'min_price': 15, 'max_price': 150, 'avg_units': 2}
        }
        
        salespeople = ['Alice Johnson', 'Bob Smith', 'Charlie Brown', 'Diana Prince', 'Eve Wilson', 'Frank Miller']
        regions = ['North America', 'Europe', 'Asia Pacific', 'Latin America']
        customer_types = ['Individual', 'Small Business', 'Enterprise', 'Government']
        
        sales_data = []
        
        for i in range(num_records):
            # Random date within range
            random_date = self.start_date + timedelta(
                days=random.randint(0, (self.end_date - self.start_date).days)
            )
            
            # Select product category
            category = random.choice(list(products.keys()))
            product_info = products[category]
            
            # Generate price and quantity
            unit_price = round(random.uniform(product_info['min_price'], product_info['max_price']), 2)
            quantity = max(1, int(np.random.poisson(product_info['avg_units'])))
            total_amount = round(unit_price * quantity, 2)
            
            # Add seasonal trends
            month = random_date.month
            seasonal_multiplier = 1.0
            if month in [11, 12]:  # Holiday season
                seasonal_multiplier = 1.3
            elif month in [6, 7, 8]:  # Summer season
                seasonal_multiplier = 1.1
            
            total_amount = round(total_amount * seasonal_multiplier, 2)
            
            sales_data.append({
                'transaction_id': f'TXN{i+1:06d}',
                'date': random_date.strftime('%Y-%m-%d'),
                'salesperson': random.choice(salespeople),
                'customer_type': random.choice(customer_types),
                'region': random.choice(regions),
                'product_category': category,
                'unit_price': unit_price,
                'quantity': quantity,
                'total_amount': total_amount,
                'discount_percent': round(random.uniform(0, 15), 1),
                'customer_satisfaction': round(random.uniform(3.0, 5.0), 1),
                'payment_method': random.choice(['Credit Card', 'Cash', 'Bank Transfer', 'Check']),
                'shipping_cost': round(random.uniform(5, 25), 2) if random.random() > 0.3 else 0
            })
        
        return pd.DataFrame(sales_data)
    
    def generate_financial_data(self):
        """Generate monthly financial data"""
        months = pd.date_range(start=self.start_date, end=self.end_date, freq='M')
        
        financial_data = []
        cumulative_revenue = 0
        
        for month in months:
            # Base revenue with growth trend
            base_revenue = 80000 + (month.month - 1) * 2000  # Growth over year
            
            # Add seasonality
            seasonal_factor = 1.0
            if month.month in [11, 12]:  # Holiday boost
                seasonal_factor = 1.4
            elif month.month in [1, 2]:  # Post-holiday dip
                seasonal_factor = 0.8
            
            # Add random variation
            revenue = base_revenue * seasonal_factor * random.uniform(0.85, 1.15)
            
            # Calculate expenses (typically 60-80% of revenue)
            expense_ratio = random.uniform(0.60, 0.80)
            expenses = revenue * expense_ratio
            
            # Break down expenses
            cost_of_goods = revenue * random.uniform(0.30, 0.45)
            marketing_expenses = revenue * random.uniform(0.05, 0.12)
            operational_expenses = revenue * random.uniform(0.15, 0.25)
            admin_expenses = expenses - cost_of_goods - marketing_expenses - operational_expenses
            
            profit = revenue - expenses
            cumulative_revenue += revenue
            
            financial_data.append({
                'month': month.strftime('%Y-%m'),
                'revenue': round(revenue, 2),
                'cost_of_goods_sold': round(cost_of_goods, 2),
                'marketing_expenses': round(marketing_expenses, 2),
                'operational_expenses': round(operational_expenses, 2),
                'administrative_expenses': round(admin_expenses, 2),
                'total_expenses': round(expenses, 2),
                'gross_profit': round(revenue - cost_of_goods, 2),
                'net_profit': round(profit, 2),
                'profit_margin': round((profit / revenue) * 100, 2),
                'cumulative_revenue': round(cumulative_revenue, 2),
                'cash_flow': round(profit + random.uniform(-5000, 10000), 2)  # Add cash flow variation
            })
        
        return pd.DataFrame(financial_data)
    
    def generate_employee_data(self, num_employees=150):
        """Generate employee and HR data"""
        departments = {
            'Sales': 35,
            'Marketing': 20,
            'Engineering': 40,
            'HR': 10,
            'Finance': 15,
            'Operations': 20,
            'Customer Support': 10
        }
        
        positions = {
            'Sales': ['Sales Rep', 'Senior Sales Rep', 'Sales Manager', 'VP Sales'],
            'Marketing': ['Marketing Specialist', 'Marketing Manager', 'CMO'],
            'Engineering': ['Software Engineer', 'Senior Engineer', 'Tech Lead', 'Engineering Manager', 'CTO'],
            'HR': ['HR Specialist', 'HR Manager', 'CHRO'],
            'Finance': ['Accountant', 'Financial Analyst', 'Finance Manager', 'CFO'],
            'Operations': ['Operations Specialist', 'Operations Manager', 'COO'],
            'Customer Support': ['Support Rep', 'Support Manager']
        }
        
        employee_data = []
        employee_id = 1
        
        for department, count in departments.items():
            for _ in range(count):
                position = random.choice(positions[department])
                
                # Salary ranges by department and position
                base_salary = {
                    'Sales': {'Sales Rep': 45000, 'Senior Sales Rep': 65000, 'Sales Manager': 85000, 'VP Sales': 150000},
                    'Marketing': {'Marketing Specialist': 50000, 'Marketing Manager': 75000, 'CMO': 180000},
                    'Engineering': {'Software Engineer': 75000, 'Senior Engineer': 95000, 'Tech Lead': 115000, 
                                  'Engineering Manager': 130000, 'CTO': 200000},
                    'HR': {'HR Specialist': 45000, 'HR Manager': 75000, 'CHRO': 160000},
                    'Finance': {'Accountant': 50000, 'Financial Analyst': 60000, 'Finance Manager': 85000, 'CFO': 180000},
                    'Operations': {'Operations Specialist': 50000, 'Operations Manager': 75000, 'COO': 170000},
                    'Customer Support': {'Support Rep': 40000, 'Support Manager': 65000}
                }
                
                salary = base_salary[department][position] * random.uniform(0.9, 1.3)
                
                # Generate performance and satisfaction scores
                performance_score = round(random.uniform(2.5, 5.0), 1)
                satisfaction_score = round(random.uniform(2.0, 5.0), 1)
                
                # Years of experience
                years_experience = random.randint(0, 15)
                
                employee_data.append({
                    'employee_id': f'EMP{employee_id:04d}',
                    'department': department,
                    'position': position,
                    'salary': round(salary, 2),
                    'years_experience': years_experience,
                    'performance_score': performance_score,
                    'satisfaction_score': satisfaction_score,
                    'training_hours': random.randint(10, 80),
                    'vacation_days_used': random.randint(5, 25),
                    'overtime_hours': random.randint(0, 100),
                    'hire_date': (datetime.now() - timedelta(days=random.randint(30, 1825))).strftime('%Y-%m-%d')
                })
                
                employee_id += 1
        
        return pd.DataFrame(employee_data)
    
    def generate_customer_data(self, num_customers=500):
        """Generate customer data"""
        industries = ['Technology', 'Healthcare', 'Finance', 'Retail', 'Manufacturing', 
                     'Education', 'Government', 'Non-profit']
        company_sizes = ['Small (1-50)', 'Medium (51-200)', 'Large (201-1000)', 'Enterprise (1000+)']
        
        customer_data = []
        
        for i in range(num_customers):
            # Customer acquisition date
            acquisition_date = self.start_date + timedelta(
                days=random.randint(0, (self.end_date - self.start_date).days)
            )
            
            # Calculate customer lifetime value
            months_active = max(1, (datetime.now() - acquisition_date).days // 30)
            monthly_value = random.uniform(500, 5000)
            lifetime_value = monthly_value * months_active * random.uniform(0.8, 1.2)
            
            customer_data.append({
                'customer_id': f'CUST{i+1:05d}',
                'industry': random.choice(industries),
                'company_size': random.choice(company_sizes),
                'acquisition_date': acquisition_date.strftime('%Y-%m-%d'),
                'lifetime_value': round(lifetime_value, 2),
                'monthly_avg_spend': round(monthly_value, 2),
                'satisfaction_score': round(random.uniform(2.5, 5.0), 1),
                'support_tickets': random.randint(0, 20),
                'contract_value': round(random.uniform(10000, 100000), 2),
                'renewal_probability': round(random.uniform(0.3, 0.95), 2),
                'churn_risk': random.choice(['Low', 'Medium', 'High']),
                'payment_terms': random.choice(['Net 30', 'Net 60', 'Prepaid'])
            })
        
        return pd.DataFrame(customer_data)
    
    def save_to_database(self, db_path='business_data.db'):
        """Save all generated data to SQLite database"""
        # Generate all datasets
        sales_df = self.generate_sales_data(2000)
        financial_df = self.generate_financial_data()
        employee_df = self.generate_employee_data()
        customer_df = self.generate_customer_data()
        
        # Create database connection
        conn = sqlite3.connect(db_path)
        
        # Save to database
        sales_df.to_sql('sales', conn, if_exists='replace', index=False)
        financial_df.to_sql('financial', conn, if_exists='replace', index=False)
        employee_df.to_sql('employees', conn, if_exists='replace', index=False)
        customer_df.to_sql('customers', conn, if_exists='replace', index=False)
        
        conn.close()
        
        return {
            'sales': sales_df,
            'financial': financial_df,
            'employees': employee_df,
            'customers': customer_df
        }
    
    def save_to_csv(self, output_dir='sample_data'):
        """Save all generated data to CSV files"""
        import os
        
        # Create output directory if it doesn't exist
        os.makedirs(output_dir, exist_ok=True)
        
        # Generate all datasets
        datasets = self.save_to_database()  # This also returns the dataframes
        
        # Save to CSV
        for name, df in datasets.items():
            df.to_csv(f'{output_dir}/{name}_data.csv', index=False)
        
        return datasets

# Example usage and testing
if __name__ == "__main__":
    # Generate sample data
    generator = SampleDataGenerator()
    
    print("Generating sample business data...")
    
    # Save to database
    data = generator.save_to_database()
    print(f"✅ Generated and saved data to business_data.db")
    
    # Save to CSV files
    generator.save_to_csv()
    print(f"✅ Generated and saved CSV files to sample_data/ directory")
    
    # Print summary statistics
    print("\n📊 Data Summary:")
    print(f"Sales records: {len(data['sales'])}")
    print(f"Financial months: {len(data['financial'])}")
    print(f"Employees: {len(data['employees'])}")
    print(f"Customers: {len(data['customers'])}")
    
    print(f"\nTotal sales amount: ${data['sales']['total_amount'].sum():,.2f}")
    print(f"Average monthly revenue: ${data['financial']['revenue'].mean():,.2f}")
    print(f"Total payroll: ${data['employees']['salary'].sum():,.2f}")
