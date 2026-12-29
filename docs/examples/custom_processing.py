#!/usr/bin/env python3
"""
Custom Data Processing Example

This example shows how to extend Cascadia with custom data processing
logic for specific data sources or analysis requirements.
"""

import sys
from pathlib import Path
import pandas as pd
import geopandas as gpd

# Add the checkout root when running this file directly.
if __name__ == '__main__' and __spec__ is None:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from src.data.processing import DataProcessor
from src.data.integration import DataIntegrator
from src.utils.config import config
from src.utils.h3_utils import H3Processor


RISK_WEIGHTS = {
    'air_quality': 0.4,
    'water_quality': 0.3,
    'soil_contamination': 0.3,
}


class CustomDataProcessor(DataProcessor):
    """Extended data processor with custom logic."""

    def process_environmental_data(self, source_name: str) -> pd.DataFrame | None:
        """Custom processing for environmental data with specialized logic."""
        print(f"Processing environmental data: {source_name}")

        # Load raw data
        raw_path = config.get_raw_data_path(source_name, 'geojson')
        gdf = self.load_geospatial_data(raw_path)

        if gdf is None or 'environmental_score' not in gdf:
            return None

        gdf = self.clean_environmental_data(gdf)
        if gdf.empty:
            return None

        return self.aggregate_environmental_to_h3(gdf, 'environmental_score')

    def clean_environmental_data(self, gdf: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
        """Custom cleaning logic for environmental data."""
        # Remove invalid environmental readings
        gdf = gdf[gdf['environmental_score'] >= 0]
        gdf = gdf[gdf['environmental_score'] <= 100]

        # Standardize coordinate reference system
        if gdf.crs is None:
            gdf = gdf.set_crs('EPSG:4326')
        gdf = gdf.to_crs('EPSG:4326')

        # Remove outliers using IQR method
        Q1 = gdf['environmental_score'].quantile(0.25)
        Q3 = gdf['environmental_score'].quantile(0.75)
        IQR = Q3 - Q1
        gdf = gdf[
            (gdf['environmental_score'] >= Q1 - 1.5 * IQR) &
            (gdf['environmental_score'] <= Q3 + 1.5 * IQR)
        ]

        return gdf

    def aggregate_environmental_to_h3(self, gdf: gpd.GeoDataFrame,
                                    value_column: str) -> pd.DataFrame:
        """Custom H3 aggregation for environmental data."""
        return H3Processor(resolution=11).aggregate_to_h3(gdf, value_column, 'mean')


class CustomIntegrator(DataIntegrator):
    """Extended integrator with custom analysis methods."""

    def create_environmental_risk_index(
        self, env_data: dict[str, pd.DataFrame]
    ) -> gpd.GeoDataFrame | None:
        """Classify a supplied score or a weighted set of three environmental factors."""
        print("Creating environmental risk index...")
        if set(env_data) == {'environmental'}:
            weights = {'environmental': 1.0}
        elif set(env_data) == set(RISK_WEIGHTS):
            weights = RISK_WEIGHTS
        else:
            print("Supply an environmental score or all three risk factors")
            return None

        # A missing factor is unknown risk. Only classify cells with every reading.
        tables = {name: table.dropna(subset=['value']) for name, table in env_data.items()}
        merged_df = self.merge_h3_data(tables, how='inner')
        if merged_df.empty:
            print("No cells have all required environmental readings")
            return None

        merged_df['environmental_risk_index'] = sum(
            weight * merged_df[f'{name}_value'] for name, weight in weights.items()
        )
        merged_df['risk_category'] = pd.cut(
            merged_df['environmental_risk_index'],
            bins=[0, 25, 50, 75, 100],
            labels=['Low', 'Moderate', 'High', 'Critical'],
            include_lowest=True,
        )
        return self.h3_processor.h3_dataframe_to_geodataframe(merged_df)

    def analyze_spatial_patterns(self, integrated_data: gpd.GeoDataFrame):
        """Analyze spatial patterns in the data."""
        print("Analyzing spatial patterns...")

        analysis_results = {
            'spatial_autocorrelation': {},
            'hotspots': {},
            'clusters': {}
        }

        # Simple spatial analysis: identify high-value clusters
        for column in integrated_data.columns:
            if column not in ['h3_index', 'geometry'] and integrated_data[column].dtype in ['float64', 'int64']:
                values = integrated_data[column]

                # Find top 10% highest values
                threshold = values.quantile(0.9)
                hotspots = integrated_data[values >= threshold]

                analysis_results['hotspots'][column] = {
                    'count': len(hotspots),
                    'percentage': len(hotspots) / len(integrated_data) * 100,
                    'mean_value': hotspots[column].mean()
                }

        return analysis_results

def custom_workflow_example():
    """Demonstrate custom processing workflow."""
    print("🔬 Custom Cascadia Processing Example")
    print("=" * 50)

    custom_processor = CustomDataProcessor()
    custom_integrator = CustomIntegrator()

    print("\n🌿 Processing environmental data...")
    # A single precomputed score and the three raw factors are alternative inputs.
    if config.get_raw_data_path('environmental').is_file():
        environmental_sources = ['environmental']
    else:
        environmental_sources = list(RISK_WEIGHTS)
    env_data = {}
    for source in environmental_sources:
        env_df = custom_processor.process_environmental_data(source)
        if env_df is None or env_df.empty:
            print(f"✗ No usable environmental readings for {source}")
            return
        env_data[source] = env_df
        print(f"✓ {source} processed: {len(env_df)} H3 cells")
        print(f"  Mean environmental score: {env_df['value'].mean():.2f}")
        print(f"  Score range: {env_df['value'].min():.2f} - {env_df['value'].max():.2f}")

    risk_data = custom_integrator.create_environmental_risk_index(env_data)
    if risk_data is not None:
        print("✓ Environmental risk index created")
        print(f"  Risk categories: {risk_data['risk_category'].value_counts().to_dict()}")

    # The separate spatial analysis is optional and uses standard processed tables.
    sources = ['earthquakes', 'us_states']
    if not any(config.get_processed_data_path(source).is_file() for source in sources):
        print("Skipping spatial analysis without processed earthquake or state data")
        return

    print("\n🔗 Custom integration...")
    integrated_data = custom_integrator.create_visualization_dataset(sources)
    if integrated_data is not None:
        print(f"✓ Custom integration complete: {len(integrated_data)} features")

        # Analyze spatial patterns
        patterns = custom_integrator.analyze_spatial_patterns(integrated_data)
        print("\n📊 Spatial Pattern Analysis:")

        for layer, hotspots in patterns['hotspots'].items():
            print(f"  {layer} hotspots:")
            print(f"    Count: {hotspots['count']}")
            print(f"    Percentage: {hotspots['percentage']:.1f}%")
            print(f"    Mean value: {hotspots['mean_value']:.2f}")

    print("\n🎉 Custom processing complete!")

if __name__ == '__main__':
    custom_workflow_example()
