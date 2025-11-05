import os

class ReportAgent:
    """Agent responsible for generating natural language reports"""
    
    def __init__(self, model_name="llama3.2", use_ollama=False):
        """Initialize the report agent"""
        self.llm = None
        print(" Report Agent initialized")
    
    def generate_report(self, data, query):
        """Generate a natural language report based on data and query"""
        query_lower = query.lower()
        
        # Analyze query intent and generate appropriate response
        if 'peak' in query_lower or 'highest' in query_lower or 'maximum' in query_lower:
            return self._analyze_peak_data(data, query)
        elif 'deficit' in query_lower or 'shortage' in query_lower or 'shortfall' in query_lower:
            return self._analyze_deficits(data, query)
        elif 'region' in query_lower or 'area' in query_lower or 'location' in query_lower:
            return self._analyze_regional(data, query)
        elif 'insight' in query_lower or 'summary' in query_lower or 'overview' in query_lower:
            return self._analyze_insights(data, query)
        elif 'average' in query_lower or 'mean' in query_lower:
            return self._analyze_averages(data, query)
        elif 'trend' in query_lower or 'pattern' in query_lower:
            return self._analyze_trends(data, query)
        else:
            return self._generate_generic_report(data, query)
    
    def _analyze_peak_data(self, data, query):
        """Analyze peak-related queries"""
        if isinstance(data, dict) and 'demand' in data:
            surplus = data['supply'] - data['demand']
            status = " adequate" if surplus >= 0 else " insufficient"
            
            report = f"##  Peak Demand Analysis\n\n"
            report += f"### Key Findings:\n\n"
            report += f"The highest demand recorded was **{data['demand']:.1f} MW** in the **{data['region']}** region on **{data['date']}**.\n\n"
            
            if surplus >= 0:
                report += f"During this peak period, supply was {status} with a surplus of **{surplus:.1f} MW** ({(surplus/data['demand']*100):.1f}% excess capacity).\n\n"
            else:
                report += f"During this peak period, supply was {status}, falling short by **{abs(surplus):.1f} MW** ({(abs(surplus)/data['demand']*100):.1f}% deficit).\n\n"
            
            report += f"### Environmental Context:\n"
            report += f"- Temperature during peak: **{data['temperature']:.1f}°C**\n"
            report += f"- This suggests {'high cooling demand likely contributed to peak usage' if data['temperature'] > 30 else 'moderate weather conditions during peak'}\n\n"
            
            report += f"###  Recommendations:\n"
            if surplus < 0:
                report += f"- **URGENT:** Increase generation capacity by at least {abs(surplus):.0f} MW in {data['region']}\n"
                report += f"- Implement demand response programs for peak hours\n"
            else:
                report += f"- Current capacity is adequate but monitor growth trends\n"
            report += f"- Consider load balancing strategies for the {data['region']} region\n"
            
            return report
        
        return self._generate_generic_report(data, query)
    
    def _analyze_deficits(self, data, query):
        """Analyze deficit-related queries"""
        if isinstance(data, list) and len(data) > 0:
            total_deficits = len(data)
            total_deficit_mw = sum(d['deficit'] for d in data)
            avg_deficit = total_deficit_mw / total_deficits
            
            # Find most affected region
            region_deficits = {}
            for d in data:
                region_deficits[d['region']] = region_deficits.get(d['region'], 0) + 1
            worst_region = max(region_deficits, key=region_deficits.get)
            
            report = f"##  Supply Deficit Analysis\n\n"
            report += f"### Overall Situation:\n\n"
            report += f"Analysis reveals **{total_deficits} instances** of supply deficits across all regions, totaling **{total_deficit_mw:.1f} MW** of unmet demand.\n\n"
            report += f"- Average deficit per occurrence: **{avg_deficit:.1f} MW**\n"
            report += f"- Most affected region: **{worst_region}** ({region_deficits[worst_region]} occurrences)\n\n"
            
            report += f"###  Critical Cases (Top 5):\n\n"
            sorted_deficits = sorted(data, key=lambda x: x['deficit'], reverse=True)[:5]
            
            for i, deficit in enumerate(sorted_deficits, 1):
                severity = "CRITICAL" if deficit['deficit_percentage'] > 10 else "MODERATE" if deficit['deficit_percentage'] > 5 else "MINOR"
                report += f"**{i}. {deficit['date']} - {deficit['region']}** [{severity}]\n"
                report += f"   - Demand: {deficit['demand']:.1f} MW | Supply: {deficit['supply']:.1f} MW\n"
                report += f"   - Shortfall: **{deficit['deficit']:.1f} MW** ({deficit['deficit_percentage']:.1f}%)\n\n"
            
            report += f"###  Action Plan:\n"
            report += f"1. **Immediate:** Add {avg_deficit*1.2:.0f} MW reserve capacity in {worst_region}\n"
            report += f"2. **Short-term:** Implement load shedding protocols for deficit periods\n"
            report += f"3. **Long-term:** Invest in distributed generation and energy storage\n"
            
            return report
        elif isinstance(data, list) and len(data) == 0:
            return "##  Excellent News!\n\nNo supply deficits detected in the dataset. All regions consistently maintained adequate supply to meet demand across all recorded periods."
        
        return self._generate_generic_report(data, query)
    
    def _analyze_regional(self, data, query):
        """Analyze regional comparisons"""
        if isinstance(data, dict) and 'demand_mw' in data:
            report = f"##  Regional Performance Analysis\n\n"
            
            # Analyze demand patterns
            demand_data = data['demand_mw']
            if 'mean' in demand_data:
                regions = list(demand_data['mean'].keys())
                demands = list(demand_data['mean'].values())
                highest_demand_region = regions[demands.index(max(demands))]
                lowest_demand_region = regions[demands.index(min(demands))]
                
                report += f"### Demand Characteristics:\n\n"
                report += f"- **Highest demand region:** {highest_demand_region} ({max(demands):.1f} MW average)\n"
                report += f"- **Lowest demand region:** {lowest_demand_region} ({min(demands):.1f} MW average)\n"
                report += f"- **Demand range:** {max(demands) - min(demands):.1f} MW difference between regions\n\n"
            
            # Analyze supply patterns
            supply_data = data.get('supply_mw', {})
            if 'mean' in supply_data:
                supplies = list(supply_data['mean'].values())
                report += f"### Supply Performance:\n\n"
                for region, supply in supply_data['mean'].items():
                    demand = demand_data['mean'].get(region, 0)
                    ratio = (supply / demand * 100) if demand > 0 else 0
                    status = "✅" if ratio >= 100 else "⚠️"
                    report += f"{status} **{region}:** {supply:.1f} MW supply ({ratio:.0f}% of demand)\n"
            
            report += f"\n###  Strategic Insights:\n"
            report += f"- Focus infrastructure investment in {highest_demand_region} (highest demand)\n"
            report += f"- Consider load redistribution from high to low demand areas\n"
            report += f"- Implement region-specific demand management strategies\n"
            
            return report
        
        return self._generate_generic_report(data, query)
    
    def _analyze_insights(self, data, query):
        """Generate comprehensive insights"""
        if isinstance(data, dict):
            report = f"## Key Energy Management Insights\n\n"
            
            if 'total_records' in data:
                report += f"### Dataset Overview:\n"
                report += f"- Total data points analyzed: **{data['total_records']}**\n"
                report += f"- Deficit occurrences: **{data.get('deficit_occurrences', 0)}** ({data.get('deficit_percentage', 0):.1f}%)\n\n"
            
            if 'avg_demand' in data:
                report += f"### Demand-Supply Balance:\n"
                report += f"- Average demand: **{data['avg_demand']:.1f} MW**\n"
                report += f"- Average supply: **{data['avg_supply']:.1f} MW**\n"
                balance = data['avg_supply'] - data['avg_demand']
                if balance > 0:
                    report += f"- Overall surplus: **+{balance:.1f} MW** \n\n"
                else:
                    report += f"- Overall deficit: **{balance:.1f} MW** \n\n"
            
            if 'highest_demand_region' in data:
                report += f"### Regional Highlights:\n"
                report += f"- Peak demand region: **{data['highest_demand_region']}**\n"
                report += f"- Most efficient region: **{data.get('most_efficient_region', 'N/A')}**\n\n"
            
            report += f"###  Priority Actions:\n"
            if data.get('deficit_percentage', 0) > 5:
                report += f"1. **HIGH PRIORITY:** Address supply deficits ({data.get('deficit_percentage', 0):.1f}% of time)\n"
            report += f"2. Optimize load distribution across regions\n"
            report += f"3. Develop predictive models for demand forecasting\n"
            report += f"4. Invest in renewable energy and storage solutions\n"
            
            return report
        
        return self._generate_generic_report(data, query)
    
    def _analyze_averages(self, data, query):
        """Analyze average-related queries"""
        if isinstance(data, dict):
            report = f"##  Average Performance Metrics\n\n"
            
            for key, value in data.items():
                formatted_key = key.replace('_', ' ').title()
                if isinstance(value, (int, float)):
                    report += f"- **{formatted_key}:** {value:.2f}\n"
                else:
                    report += f"- **{formatted_key}:** {value}\n"
            
            return report
        
        return self._generate_generic_report(data, query)
    
    def _analyze_trends(self, data, query):
        """Analyze trend-related queries"""
        return f"##  Trend Analysis\n\nBased on the available data:\n\n{self._generate_generic_report(data, query)}"
    
    def _generate_generic_report(self, data, query):
        """Generate generic report for unrecognized queries"""
        if isinstance(data, dict):
            report = "### Data Summary:\n\n"
            for key, value in data.items():
                formatted_key = key.replace('_', ' ').title()
                if isinstance(value, (int, float)):
                    report += f"- **{formatted_key}:** {value:.2f}\n"
                else:
                    report += f"- **{formatted_key}:** {value}\n"
            return report
        elif isinstance(data, list):
            return f"Found **{len(data)}** matching records. Use more specific queries like 'show deficits' or 'peak demand' for detailed analysis."
        else:
            return f"**Result:** {data}"
    
    def summarize_deficits(self, deficit_data):
        """Generate summary of supply deficits"""
        return self.generate_report(deficit_data, "analyze supply deficits")
    
    def explain_peak_demand(self, peak_data):
        """Explain peak demand patterns"""
        return self.generate_report(peak_data, "explain peak demand")
    
    def regional_analysis_report(self, regional_data):
        """Generate regional analysis report"""
        return self.generate_report(regional_data, "show regional analysis")
    
    def load_outage_report(self, outage_file):
        """Load and summarize outage report"""
        try:
            with open(outage_file, 'r') as f:
                content = f.read()
            return content
        except FileNotFoundError:
            return f"Outage report not found: {outage_file}"
    
    def summarize_outages(self, outage_folder='data/outages'):
        """Summarize all outage reports"""
        if not os.path.exists(outage_folder):
            return "##  Outage Reports\n\nNo outage reports folder found. Create a folder at `data/outages/` to track power outages."
        
        outage_files = [f for f in os.listdir(outage_folder) if f.endswith('.txt')]
        
        if not outage_files:
            return "##  Outage Reports\n\n No outage reports found. This indicates stable grid operations."
        
        report = f"##  Outage Summary Report\n\n"
        report += f"**Total incidents documented:** {len(outage_files)}\n\n"
        
        for i, file in enumerate(outage_files, 1):
            filepath = os.path.join(outage_folder, file)
            content = self.load_outage_report(filepath)
            report += f"### Incident {i}: {file.replace('.txt', '').replace('_', ' ').title()}\n\n"
            report += f"{content}\n\n"
            report += "---\n\n"
        
        report += "###  Preventive Measures:\n"
        report += "- Conduct root cause analysis for recurring issues\n"
        report += "- Implement predictive maintenance schedules\n"
        report += "- Upgrade aging infrastructure in affected areas\n"
        report += "- Establish redundant power paths for critical loads\n"
        
        return report