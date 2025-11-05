import pandas as pd

class AnalysisAgent:
    """Agent responsible for analyzing energy data and identifying issues"""
    
    def __init__(self):
        """Initialize the analysis agent"""
        print(" Analysis Agent initialized")
    
    def analyze_supply_deficit(self, df):
        """Identify days with supply deficits"""
        df = df.copy()
        df['deficit'] = df['demand_mw'] - df['supply_mw']
        
        # Filter only deficit days
        deficit_days = df[df['deficit'] > 0]
        
        if deficit_days.empty:
            return []
        
        results = []
        for _, row in deficit_days.iterrows():
            results.append({
                'date': row['date'],
                'region': row['region'],
                'demand': float(row['demand_mw']),
                'supply': float(row['supply_mw']),
                'deficit': float(row['deficit']),
                'deficit_percentage': float((row['deficit'] / row['demand_mw']) * 100)
            })
        
        return results
    
    def regional_summary(self, df):
        """Analyze data by region"""
        summary = df.groupby('region').agg({
            'demand_mw': ['mean', 'max', 'min'],
            'supply_mw': ['mean', 'max', 'min']
        }).round(2)
        
        return summary.to_dict()
    
    def identify_peak_hours(self, df):
        """Identify peak demand hours"""
        peak_data = df.nlargest(10, 'demand_mw')
        
        results = []
        for _, row in peak_data.iterrows():
            results.append({
                'date': row['date'],
                'hour': int(row['hour']),
                'region': row['region'],
                'demand': float(row['demand_mw']),
                'temperature': float(row['temperature_c'])
            })
        
        return results
    
    def calculate_efficiency(self, df):
        """Calculate supply efficiency by region"""
        df = df.copy()
        df['efficiency'] = (df['supply_mw'] / df['demand_mw'] * 100).round(2)
        
        efficiency_by_region = df.groupby('region')['efficiency'].agg(['mean', 'min']).round(2)
        
        return efficiency_by_region.to_dict()
    
    def detect_anomalies(self, df):
        """Detect unusual demand patterns"""
        df = df.copy()
        
        # Calculate z-score for demand
        mean_demand = df['demand_mw'].mean()
        std_demand = df['demand_mw'].std()
        df['z_score'] = ((df['demand_mw'] - mean_demand) / std_demand).abs()
        
        # Anomalies are data points with z-score > 2
        anomalies = df[df['z_score'] > 2]
        
        results = []
        for _, row in anomalies.iterrows():
            results.append({
                'date': row['date'],
                'region': row['region'],
                'demand': float(row['demand_mw']),
                'deviation': float(row['z_score'])
            })
        
        return results
    
    def generate_insights(self, df):
        """Generate key insights from the data"""
        total_records = len(df)
        deficit_count = len(df[df['demand_mw'] > df['supply_mw']])
        
        insights = {
            'total_records': total_records,
            'deficit_occurrences': deficit_count,
            'deficit_percentage': round((deficit_count / total_records) * 100, 2),
            'avg_demand': float(df['demand_mw'].mean().round(2)),
            'avg_supply': float(df['supply_mw'].mean().round(2)),
            'highest_demand_region': df.groupby('region')['demand_mw'].mean().idxmax(),
            'most_efficient_region': df.groupby('region').apply(
                lambda x: (x['supply_mw'].sum() / x['demand_mw'].sum())
            ).idxmax()
        }
        
        return insights