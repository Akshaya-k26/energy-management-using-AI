import pandas as pd
import os

class DataAgent:
    """Agent responsible for loading and retrieving energy data"""
    
    def __init__(self, data_path='data/consumption.csv'):
        """Initialize the data agent with consumption data"""
        if not os.path.exists(data_path):
            raise FileNotFoundError(f"Data file not found: {data_path}")
        
        self.df = pd.read_csv(data_path)
        print(f"Data loaded: {len(self.df)} records")
    
    def get_peak_demand(self):
        """Find the peak demand across all regions"""
        max_row = self.df.loc[self.df['demand_mw'].idxmax()]
        return {
            'date': max_row['date'],
            'region': max_row['region'],
            'demand': float(max_row['demand_mw']),
            'supply': float(max_row['supply_mw']),
            'temperature': float(max_row['temperature_c'])
        }
    
    def get_data_summary(self):
        """Get statistical summary of the data"""
        summary = self.df.describe().to_dict()
        return summary
    
    def filter_by_region(self, region):
        """Filter data by specific region"""
        filtered = self.df[self.df['region'] == region]
        return filtered
    
    def get_all_regions(self):
        """Get list of all regions"""
        return self.df['region'].unique().tolist()
    
    def get_date_range(self):
        """Get the date range of the data"""
        return {
            'start_date': self.df['date'].min(),
            'end_date': self.df['date'].max(),
            'total_days': len(self.df['date'].unique())
        }
    
    def get_region_data(self, region):
        """Get comprehensive data for a specific region"""
        region_df = self.filter_by_region(region)
        
        if region_df.empty:
            return None
        
        return {
            'region': region,
            'avg_demand': float(region_df['demand_mw'].mean()),
            'max_demand': float(region_df['demand_mw'].max()),
            'avg_supply': float(region_df['supply_mw'].mean()),
            'total_records': len(region_df)
        }