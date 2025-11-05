from agents.data_agent import DataAgent
from agents.analysis_agent import AnalysisAgent
from agents.report_agent import ReportAgent
import sys

class PowerManagementSystem:
    """Multi-agent system for energy management"""

    def __init__(self):
        """Initialize all agents"""
        print("\n Initializing Power Management System...\n")
        try:
            self.data_agent = DataAgent('data/consumption.csv')
            self.analysis_agent = AnalysisAgent()
            self.report_agent = ReportAgent()
            
            # Dynamic agent registry for extensibility
            self.agents = {
                'data': self.data_agent,
                'analysis': self.analysis_agent,
                'report': self.report_agent
            }

            # Query routing dictionary
            self.query_routes = {
                'peak demand': self._handle_peak_demand,
                'highest demand': self._handle_peak_demand,
                'outage': self._handle_outages,
                'deficit': self._handle_deficits,
                'shortage': self._handle_deficits,
                'region': self._handle_region_analysis,
                'insight': self._handle_insights,
                'summary': self._handle_insights
            }

            print("\n All agents initialized successfully!\n")
        except Exception as e:
            print(f" Error initializing system: {e}")
            sys.exit(1)

    # ----------------- Query Handlers -----------------
    def _handle_peak_demand(self, query):
        data = self.data_agent.get_peak_demand()
        print(" Peak Demand Data:")
        for key, value in data.items():
            print(f"  {key}: {value}")
        return self.report_agent.explain_peak_demand(data)

    def _handle_outages(self, query):
        print(" Loading outage reports...")
        return self.report_agent.summarize_outages()

    def _handle_deficits(self, query):
        df = self.data_agent.df
        deficits = self.analysis_agent.analyze_supply_deficit(df)
        if deficits:
            print(f" Found {len(deficits)} supply deficit occurrences:")
            for d in deficits[:5]:
                print(f"  - {d['date']}, {d['region']}: {d['deficit']:.1f} MW deficit")
        else:
            print(" No supply deficits found")
        return self.report_agent.summarize_deficits(deficits)

    def _handle_region_analysis(self, query):
        regions = self.data_agent.get_all_regions()
        df = self.data_agent.df
        regional_summary = self.analysis_agent.regional_summary(df)
        print(" Regional Summary:")
        print(f"  Regions: {', '.join(regions)}")
        return self.report_agent.regional_analysis_report(regional_summary)

    def _handle_insights(self, query):
        df = self.data_agent.df
        insights = self.analysis_agent.generate_insights(df)
        print(" Key Insights:")
        for key, value in insights.items():
            print(f"  {key}: {value}")
        return self.report_agent.generate_report(insights, query)

    # ----------------- Core Methods -----------------
    def process_query(self, query):
        """Process user query and route to the correct handler"""
        query_lower = query.lower()
        print(f"\n Processing query: {query}\n")
        try:
            # Find matching handler
            for keyword, handler in self.query_routes.items():
                if keyword in query_lower:
                    return handler(query)
            # Default response if no match
            return """
 I can help with:
  • Peak demand analysis
  • Supply deficits and shortages
  • Outage summaries
  • Regional comparisons
  • General insights and summaries
  
Try asking: 'What was peak demand?' or 'Show me supply deficits'
            """
        except Exception as e:
            return f" Error processing query: {e}"

    def run_demo(self):
        """Run a demo with sample queries"""
        print("\n" + "="*60)
        print(" DEMO MODE: Running Sample Queries")
        print("="*60)

        sample_queries = [
            "What was peak demand?",
            "Were there any supply deficits?",
            "Summarize outages by region",
            "Give me key insights"
        ]

        for query in sample_queries:
            print("\n" + "-"*60)
            response = self.process_query(query)
            print(response)
            print("-"*60)
            input("\nPress Enter to continue...")

# ----------------- Entry Point -----------------
def main():
    """Main entry point"""
    system = PowerManagementSystem()

    # Demo mode if --demo is passed
    if len(sys.argv) > 1 and sys.argv[1] == '--demo':
        system.run_demo()
    else:
        print("\n Interactive Mode - Type your questions (or 'exit' to quit)")
        print("="*60)

        while True:
            query = input("\n Your query: ").strip()
            if query.lower() in ['exit', 'quit', 'q']:
                print("\n Goodbye!\n")
                break
            if not query:
                continue
            response = system.process_query(query)
            print(response)

if __name__ == "__main__":
    main()
