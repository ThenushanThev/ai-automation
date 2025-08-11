import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import mean_absolute_error, r2_score
import warnings
warnings.filterwarnings('ignore')

class AdvancedAnalytics:
    """Advanced analytics and predictive modeling for business intelligence"""
    
    def __init__(self):
        self.models = {}
        self.encoders = {}
    
    def customer_segmentation_analysis(self, customer_data, sales_data):
        """Perform customer segmentation using RFM analysis"""
        st.markdown("### 🎯 Customer Segmentation Analysis (RFM)")
        
        # Merge customer and sales data
        merged_data = sales_data.merge(
            customer_data[['customer_id', 'lifetime_value', 'satisfaction_score']], 
            left_on='customer_type', right_on='customer_id', how='left'
        )
        
        # Calculate RFM metrics
        current_date = pd.to_datetime('2024-12-31')
        
        # Group by customer type for RFM calculation
        rfm_data = sales_data.groupby('customer_type').agg({
            'date': lambda x: (current_date - pd.to_datetime(x.max())).days,  # Recency
            'transaction_id': 'count',  # Frequency
            'total_amount': 'sum'  # Monetary
        }).reset_index()
        
        rfm_data.columns = ['customer_type', 'recency', 'frequency', 'monetary']
        
        # Calculate RFM scores (1-5 scale)
        rfm_data['R_score'] = pd.qcut(rfm_data['recency'].rank(method='first'), 5, labels=[5,4,3,2,1])
        rfm_data['F_score'] = pd.qcut(rfm_data['frequency'].rank(method='first'), 5, labels=[1,2,3,4,5])
        rfm_data['M_score'] = pd.qcut(rfm_data['monetary'].rank(method='first'), 5, labels=[1,2,3,4,5])
        
        # Convert to numeric
        rfm_data['R_score'] = rfm_data['R_score'].astype(int)
        rfm_data['F_score'] = rfm_data['F_score'].astype(int)
        rfm_data['M_score'] = rfm_data['M_score'].astype(int)
        
        # Create RFM segments
        def segment_customers(row):
            if row['R_score'] >= 4 and row['F_score'] >= 4 and row['M_score'] >= 4:
                return 'Champions'
            elif row['R_score'] >= 3 and row['F_score'] >= 3 and row['M_score'] >= 3:
                return 'Loyal Customers'
            elif row['R_score'] >= 4 and row['F_score'] <= 2:
                return 'New Customers'
            elif row['R_score'] <= 2 and row['F_score'] >= 3:
                return 'At Risk'
            elif row['R_score'] <= 2 and row['F_score'] <= 2:
                return 'Lost Customers'
            else:
                return 'Potential Loyalists'
        
        rfm_data['segment'] = rfm_data.apply(segment_customers, axis=1)
        
        # Visualizations
        col1, col2 = st.columns(2)
        
        with col1:
            # RFM Segments Distribution
            segment_counts = rfm_data['segment'].value_counts()
            fig_segments = px.pie(values=segment_counts.values, names=segment_counts.index,
                                title='Customer Segments Distribution')
            st.plotly_chart(fig_segments, use_container_width=True)
        
        with col2:
            # RFM Heatmap
            rfm_summary = rfm_data.groupby('segment').agg({
                'recency': 'mean',
                'frequency': 'mean',
                'monetary': 'mean'
            }).round(2)
            
            fig_heatmap = px.imshow(rfm_summary.T, 
                                  title='RFM Segment Characteristics',
                                  labels=dict(x="Customer Segment", y="RFM Metric", color="Value"),
                                  aspect="auto")
            st.plotly_chart(fig_heatmap, use_container_width=True)
        
        # Display segment details
        st.markdown("#### Customer Segment Details")
        segment_summary = rfm_data.groupby('segment').agg({
            'customer_type': 'count',
            'monetary': ['mean', 'sum'],
            'frequency': 'mean',
            'recency': 'mean'
        }).round(2)
        
        segment_summary.columns = ['Count', 'Avg Monetary', 'Total Monetary', 'Avg Frequency', 'Avg Recency']
        st.dataframe(segment_summary)
        
        return rfm_data
    
    def sales_forecasting(self, sales_data):
        """Advanced sales forecasting using machine learning"""
        st.markdown("### 📈 Sales Forecasting")
        
        # Prepare data for forecasting
        sales_data['date'] = pd.to_datetime(sales_data['date'])
        daily_sales = sales_data.groupby('date')['total_amount'].sum().reset_index()
        daily_sales = daily_sales.sort_values('date')
        
        # Feature engineering
        daily_sales['year'] = daily_sales['date'].dt.year
        daily_sales['month'] = daily_sales['date'].dt.month
        daily_sales['day'] = daily_sales['date'].dt.day
        daily_sales['day_of_week'] = daily_sales['date'].dt.dayofweek
        daily_sales['day_of_year'] = daily_sales['date'].dt.dayofyear
        daily_sales['is_weekend'] = daily_sales['day_of_week'].isin([5, 6]).astype(int)
        
        # Create lag features
        for lag in [1, 7, 30]:
            daily_sales[f'lag_{lag}'] = daily_sales['total_amount'].shift(lag)
        
        # Rolling averages
        daily_sales['rolling_7'] = daily_sales['total_amount'].rolling(window=7).mean()
        daily_sales['rolling_30'] = daily_sales['total_amount'].rolling(window=30).mean()
        
        # Drop rows with NaN values
        daily_sales = daily_sales.dropna()
        
        # Prepare features and target
        feature_cols = ['month', 'day', 'day_of_week', 'day_of_year', 'is_weekend', 
                       'lag_1', 'lag_7', 'lag_30', 'rolling_7', 'rolling_30']
        X = daily_sales[feature_cols]
        y = daily_sales['total_amount']
        
        # Split data
        split_idx = int(len(X) * 0.8)
        X_train, X_test = X[:split_idx], X[split_idx:]
        y_train, y_test = y[:split_idx], y[split_idx:]
        
        # Train model
        rf_model = RandomForestRegressor(n_estimators=100, random_state=42)
        rf_model.fit(X_train, y_train)
        
        # Make predictions
        y_pred = rf_model.predict(X_test)
        
        # Calculate metrics
        mae = mean_absolute_error(y_test, y_pred)
        r2 = r2_score(y_test, y_pred)
        
        # Display metrics
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Mean Absolute Error", f"${mae:,.2f}")
        with col2:
            st.metric("R² Score", f"{r2:.3f}")
        
        # Visualization
        test_dates = daily_sales.iloc[split_idx:]['date']
        forecast_df = pd.DataFrame({
            'date': test_dates,
            'actual': y_test.values,
            'predicted': y_pred
        })
        
        fig_forecast = go.Figure()
        fig_forecast.add_trace(go.Scatter(x=forecast_df['date'], y=forecast_df['actual'],
                                        mode='lines', name='Actual Sales', line=dict(color='blue')))
        fig_forecast.add_trace(go.Scatter(x=forecast_df['date'], y=forecast_df['predicted'],
                                        mode='lines', name='Predicted Sales', line=dict(color='red')))
        
        fig_forecast.update_layout(title='Sales Forecasting Results',
                                 xaxis_title='Date', yaxis_title='Sales Amount ($)')
        st.plotly_chart(fig_forecast, use_container_width=True)
        
        # Feature importance
        importance_df = pd.DataFrame({
            'feature': feature_cols,
            'importance': rf_model.feature_importances_
        }).sort_values('importance', ascending=True)
        
        fig_importance = px.bar(importance_df, x='importance', y='feature',
                              orientation='h', title='Feature Importance for Sales Forecasting')
        st.plotly_chart(fig_importance, use_container_width=True)
        
        self.models['sales_forecast'] = rf_model
        return rf_model, mae, r2
    
    def churn_prediction(self, customer_data, sales_data):
        """Predict customer churn using machine learning"""
        st.markdown("### ⚠️ Customer Churn Prediction")
        
        # Calculate customer metrics
        customer_metrics = sales_data.groupby('customer_type').agg({
            'total_amount': ['sum', 'mean', 'count'],
            'date': ['min', 'max'],
            'customer_satisfaction': 'mean'
        }).reset_index()
        
        # Flatten column names
        customer_metrics.columns = ['customer_type', 'total_spent', 'avg_order_value', 'num_orders',
                                  'first_purchase', 'last_purchase', 'avg_satisfaction']
        
        # Calculate days since last purchase
        customer_metrics['last_purchase'] = pd.to_datetime(customer_metrics['last_purchase'])
        customer_metrics['days_since_last'] = (pd.to_datetime('2024-12-31') - customer_metrics['last_purchase']).dt.days
        
        # Calculate customer lifetime (days)
        customer_metrics['first_purchase'] = pd.to_datetime(customer_metrics['first_purchase'])
        customer_metrics['customer_lifetime'] = (customer_metrics['last_purchase'] - customer_metrics['first_purchase']).dt.days
        
        # Define churn (haven't purchased in 90+ days)
        customer_metrics['churned'] = (customer_metrics['days_since_last'] > 90).astype(int)
        
        # Prepare features for modeling
        feature_cols = ['total_spent', 'avg_order_value', 'num_orders', 'days_since_last', 
                       'customer_lifetime', 'avg_satisfaction']
        
        X = customer_metrics[feature_cols].fillna(0)
        y = customer_metrics['churned']
        
        # Train churn prediction model
        from sklearn.ensemble import RandomForestClassifier
        from sklearn.metrics import classification_report, confusion_matrix
        
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3, random_state=42)
        
        rf_churn = RandomForestClassifier(n_estimators=100, random_state=42)
        rf_churn.fit(X_train, y_train)
        
        # Make predictions
        y_pred = rf_churn.predict(X_test)
        y_prob = rf_churn.predict_proba(X_test)[:, 1]
        
        # Calculate metrics
        from sklearn.metrics import accuracy_score, precision_score, recall_score
        accuracy = accuracy_score(y_test, y_pred)
        precision = precision_score(y_test, y_pred, zero_division=0)
        recall = recall_score(y_test, y_pred, zero_division=0)
        
        # Display metrics
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Accuracy", f"{accuracy:.3f}")
        with col2:
            st.metric("Precision", f"{precision:.3f}")
        with col3:
            st.metric("Recall", f"{recall:.3f}")
        
        # Churn risk distribution
        customer_metrics['churn_probability'] = rf_churn.predict_proba(X)[:, 1]
        customer_metrics['risk_level'] = pd.cut(customer_metrics['churn_probability'], 
                                               bins=[0, 0.3, 0.7, 1.0], 
                                               labels=['Low Risk', 'Medium Risk', 'High Risk'])
        
        # Visualizations
        col1, col2 = st.columns(2)
        
        with col1:
            risk_counts = customer_metrics['risk_level'].value_counts()
            fig_risk = px.pie(values=risk_counts.values, names=risk_counts.index,
                            title='Customer Churn Risk Distribution')
            st.plotly_chart(fig_risk, use_container_width=True)
        
        with col2:
            # Feature importance for churn
            churn_importance = pd.DataFrame({
                'feature': feature_cols,
                'importance': rf_churn.feature_importances_
            }).sort_values('importance', ascending=True)
            
            fig_churn_imp = px.bar(churn_importance, x='importance', y='feature',
                                 orientation='h', title='Churn Prediction Feature Importance')
            st.plotly_chart(fig_churn_imp, use_container_width=True)
        
        # High-risk customers
        st.markdown("#### High-Risk Customers")
        high_risk = customer_metrics[customer_metrics['risk_level'] == 'High Risk'].head(10)
        st.dataframe(high_risk[['customer_type', 'total_spent', 'days_since_last', 
                               'avg_satisfaction', 'churn_probability']])
        
        self.models['churn_prediction'] = rf_churn
        return rf_churn
    
    def profitability_analysis(self, sales_data, financial_data):
        """Analyze profitability by different dimensions"""
        st.markdown("### 💰 Profitability Analysis")
        
        # Product category profitability
        category_profit = sales_data.groupby('product_category').agg({
            'total_amount': 'sum',
            'quantity': 'sum'
        }).reset_index()
        
        # Assume cost margin of 60% for demonstration
        category_profit['cost'] = category_profit['total_amount'] * 0.6
        category_profit['profit'] = category_profit['total_amount'] - category_profit['cost']
        category_profit['profit_margin'] = (category_profit['profit'] / category_profit['total_amount']) * 100
        
        # Regional profitability
        region_profit = sales_data.groupby('region').agg({
            'total_amount': 'sum',
            'quantity': 'sum'
        }).reset_index()
        region_profit['cost'] = region_profit['total_amount'] * 0.6
        region_profit['profit'] = region_profit['total_amount'] - region_profit['cost']
        region_profit['profit_margin'] = (region_profit['profit'] / region_profit['total_amount']) * 100
        
        # Visualizations
        col1, col2 = st.columns(2)
        
        with col1:
            fig_cat_profit = px.bar(category_profit, x='product_category', y='profit',
                                  title='Profit by Product Category',
                                  labels={'profit': 'Profit ($)', 'product_category': 'Product Category'})
            st.plotly_chart(fig_cat_profit, use_container_width=True)
        
        with col2:
            fig_region_margin = px.bar(region_profit, x='region', y='profit_margin',
                                     title='Profit Margin by Region',
                                     labels={'profit_margin': 'Profit Margin (%)', 'region': 'Region'})
            st.plotly_chart(fig_region_margin, use_container_width=True)
        
        # Profitability over time
        sales_data['date'] = pd.to_datetime(sales_data['date'])
        monthly_profit = sales_data.groupby(sales_data['date'].dt.to_period('M')).agg({
            'total_amount': 'sum'
        }).reset_index()
        monthly_profit['date'] = monthly_profit['date'].astype(str)
        monthly_profit['cost'] = monthly_profit['total_amount'] * 0.6
        monthly_profit['profit'] = monthly_profit['total_amount'] - monthly_profit['cost']
        
        fig_profit_trend = go.Figure()
        fig_profit_trend.add_trace(go.Scatter(x=monthly_profit['date'], y=monthly_profit['total_amount'],
                                            mode='lines+markers', name='Revenue', line=dict(color='blue')))
        fig_profit_trend.add_trace(go.Scatter(x=monthly_profit['date'], y=monthly_profit['cost'],
                                            mode='lines+markers', name='Cost', line=dict(color='red')))
        fig_profit_trend.add_trace(go.Scatter(x=monthly_profit['date'], y=monthly_profit['profit'],
                                            mode='lines+markers', name='Profit', line=dict(color='green')))
        
        fig_profit_trend.update_layout(title='Revenue, Cost, and Profit Trends',
                                     xaxis_title='Month', yaxis_title='Amount ($)')
        st.plotly_chart(fig_profit_trend, use_container_width=True)
        
        return category_profit, region_profit
    
    def market_basket_analysis(self, sales_data):
        """Perform market basket analysis to find product associations"""
        st.markdown("### 🛒 Market Basket Analysis")
        
        # Simulate transaction-level data
        np.random.seed(42)
        transactions = []
        
        for i in range(1000):
            # Each transaction can have 1-5 products
            num_products = np.random.randint(1, 6)
            products = np.random.choice(sales_data['product_category'].unique(), 
                                      size=num_products, replace=False)
            
            for product in products:
                transactions.append({
                    'transaction_id': f'T{i+1:04d}',
                    'product': product
                })
        
        transaction_df = pd.DataFrame(transactions)
        
        # Calculate support, confidence, and lift
        from itertools import combinations
        
        # Get unique products
        products = transaction_df['product'].unique()
        
        # Calculate product frequency
        product_counts = transaction_df.groupby('product').size()
        total_transactions = transaction_df['transaction_id'].nunique()
        
        # Find frequent itemsets
        associations = []
        
        for combo in combinations(products, 2):
            # Find transactions containing both products
            transactions_with_both = set()
            for trans_id in transaction_df['transaction_id'].unique():
                trans_products = set(transaction_df[transaction_df['transaction_id'] == trans_id]['product'])
                if set(combo).issubset(trans_products):
                    transactions_with_both.add(trans_id)
            
            if len(transactions_with_both) >= 10:  # Minimum support threshold
                support = len(transactions_with_both) / total_transactions
                
                # Calculate confidence A -> B
                trans_with_a = len(transaction_df[transaction_df['product'] == combo[0]]['transaction_id'].unique())
                confidence_ab = len(transactions_with_both) / trans_with_a if trans_with_a > 0 else 0
                
                # Calculate confidence B -> A
                trans_with_b = len(transaction_df[transaction_df['product'] == combo[1]]['transaction_id'].unique())
                confidence_ba = len(transactions_with_both) / trans_with_b if trans_with_b > 0 else 0
                
                # Calculate lift
                expected_prob = (trans_with_a / total_transactions) * (trans_with_b / total_transactions)
                lift = support / expected_prob if expected_prob > 0 else 0
                
                associations.append({
                    'Product A': combo[0],
                    'Product B': combo[1],
                    'Support': round(support, 3),
                    'Confidence A->B': round(confidence_ab, 3),
                    'Confidence B->A': round(confidence_ba, 3),
                    'Lift': round(lift, 2)
                })
        
        associations_df = pd.DataFrame(associations)
        associations_df = associations_df.sort_values('Lift', ascending=False)
        
        # Display top associations
        st.markdown("#### Top Product Associations")
        st.dataframe(associations_df.head(10))
        
        # Visualize lift values
        if len(associations_df) > 0:
            associations_df['product_pair'] = associations_df['Product A'] + ' + ' + associations_df['Product B']
            
            fig_lift = px.bar(associations_df.head(10), x='Lift', y='product_pair',
                            orientation='h', title='Product Association Lift Values')
            st.plotly_chart(fig_lift, use_container_width=True)
        
        return associations_df

# Streamlit interface for advanced analytics
def main():
    st.title("🧠 Advanced Business Analytics")
    st.markdown("### Powered by Machine Learning and AI")
    
    # Load sample data (you would connect to your actual data sources here)
    @st.cache_data
    def load_sample_data():
        from sample_data_generator import SampleDataGenerator
        generator = SampleDataGenerator()
        return generator.save_to_database()
    
    with st.spinner("Loading business data..."):
        data = load_sample_data()
    
    st.success("✅ Data loaded successfully!")
    
    # Sidebar for analytics selection
    st.sidebar.title("Analytics Modules")
    analytics_type = st.sidebar.selectbox(
        "Choose Analytics Type",
        ["Customer Segmentation", "Sales Forecasting", "Churn Prediction", 
         "Profitability Analysis", "Market Basket Analysis"]
    )
    
    # Initialize analytics engine
    analytics = AdvancedAnalytics()
    
    # Run selected analytics
    if analytics_type == "Customer Segmentation":
        analytics.customer_segmentation_analysis(data['customers'], data['sales'])
    
    elif analytics_type == "Sales Forecasting":
        analytics.sales_forecasting(data['sales'])
    
    elif analytics_type == "Churn Prediction":
        analytics.churn_prediction(data['customers'], data['sales'])
    
    elif analytics_type == "Profitability Analysis":
        analytics.profitability_analysis(data['sales'], data['financial'])
    
    elif analytics_type == "Market Basket Analysis":
        analytics.market_basket_analysis(data['sales'])
    
    # Footer
    st.markdown("---")
    st.caption("Advanced Business Analytics - Built with Streamlit, Scikit-learn, and Plotly")

if __name__ == "__main__":
    main()
