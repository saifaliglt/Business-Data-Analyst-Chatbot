"""
Chart Generator
Generates visualizations for analytics results using Plotly and Matplotlib
"""

import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
from typing import Dict, List, Optional, Any
import base64
import io

class ChartGenerator:
    """Generates various types of charts for analytics results"""
    
    @staticmethod
    def generate_line_chart(data: pd.DataFrame, x_col: str, y_col: str, 
                           title: str = "Trend Analysis", 
                           x_label: str = None, y_label: str = None) -> go.Figure:
        """Generate a line chart"""
        fig = go.Figure()
        
        fig.add_trace(go.Scatter(
            x=data[x_col],
            y=data[y_col],
            mode='lines+markers',
            name=y_col,
            line=dict(width=2, color='#1f77b4'),
            marker=dict(size=6)
        ))
        
        fig.update_layout(
            title=title,
            xaxis_title=x_label or x_col,
            yaxis_title=y_label or y_col,
            hovermode='x unified',
            template='plotly_white',
            height=400
        )
        
        return fig
    
    @staticmethod
    def generate_bar_chart(data: pd.DataFrame, x_col: str, y_col: str,
                           title: str = "Bar Chart",
                           orientation: str = 'v',
                           color_col: Optional[str] = None) -> go.Figure:
        """Generate a bar chart"""
        if orientation == 'h':
            fig = px.bar(data, y=x_col, x=y_col, orientation='h', 
                        title=title, color=color_col)
        else:
            fig = px.bar(data, x=x_col, y=y_col, title=title, color=color_col)
        
        fig.update_layout(
            template='plotly_white',
            height=400,
            showlegend=color_col is not None
        )
        
        return fig
    
    @staticmethod
    def generate_heatmap(data: pd.DataFrame, x_col: str, y_col: str, 
                        value_col: str, title: str = "Heatmap") -> go.Figure:
        """Generate a heatmap"""
        pivot_data = data.pivot_table(values=value_col, index=y_col, columns=x_col, aggfunc='sum', fill_value=0)
        
        fig = go.Figure(data=go.Heatmap(
            z=pivot_data.values,
            x=pivot_data.columns,
            y=pivot_data.index,
            colorscale='Viridis',
            text=pivot_data.values,
            texttemplate='%{text:.0f}',
            textfont={"size": 10}
        ))
        
        fig.update_layout(
            title=title,
            xaxis_title=x_col,
            yaxis_title=y_col,
            height=500,
            template='plotly_white'
        )
        
        return fig
    
    @staticmethod
    def generate_funnel_chart(stages: List[str], values: List[float], 
                             title: str = "Conversion Funnel") -> go.Figure:
        """Generate a funnel chart"""
        fig = go.Figure(go.Funnel(
            y=stages,
            x=values,
            textposition="inside",
            textinfo="value+percent initial",
            marker=dict(color=["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", "#9467bd"])
        ))
        
        fig.update_layout(
            title=title,
            template='plotly_white',
            height=400
        )
        
        return fig
    
    @staticmethod
    def generate_pie_chart(data: pd.DataFrame, names_col: str, values_col: str,
                          title: str = "Distribution") -> go.Figure:
        """Generate a pie chart"""
        fig = go.Figure(data=[go.Pie(
            labels=data[names_col],
            values=data[values_col],
            hole=0.3,
            textinfo='label+percent',
            textposition='outside'
        )])
        
        fig.update_layout(
            title=title,
            template='plotly_white',
            height=400
        )
        
        return fig
    
    @staticmethod
    def generate_scatter_plot(data: pd.DataFrame, x_col: str, y_col: str,
                            color_col: Optional[str] = None,
                            size_col: Optional[str] = None,
                            title: str = "Scatter Plot") -> go.Figure:
        """Generate a scatter plot"""
        fig = px.scatter(data, x=x_col, y=y_col, color=color_col, size=size_col,
                        title=title)
        
        fig.update_layout(
            template='plotly_white',
            height=400
        )
        
        return fig
    
    @staticmethod
    def generate_multi_line_chart(data: pd.DataFrame, x_col: str, y_cols: List[str],
                                  title: str = "Multi-Line Chart") -> go.Figure:
        """Generate a multi-line chart"""
        fig = go.Figure()
        
        colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd']
        
        for i, y_col in enumerate(y_cols):
            fig.add_trace(go.Scatter(
                x=data[x_col],
                y=data[y_col],
                mode='lines+markers',
                name=y_col,
                line=dict(width=2, color=colors[i % len(colors)])
            ))
        
        fig.update_layout(
            title=title,
            xaxis_title=x_col,
            hovermode='x unified',
            template='plotly_white',
            height=400,
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
        )
        
        return fig
    
    @staticmethod
    def chart_for_result(result: Dict[str, Any]) -> Optional[go.Figure]:
        """Automatically generate appropriate chart based on result type"""
        result_type = result.get('type')
        data = result.get('data')
        
        if not data:
            return None
        
        try:
            if result_type == 'trend_analysis':
                df = pd.DataFrame(data)
                if 'date' in df.columns and 'revenue' in df.columns:
                    return ChartGenerator.generate_line_chart(
                        df, 'date', 'revenue', 
                        title="Sales Trend Over Time"
                    )
            
            elif result_type in ['top_products', 'bottom_products']:
                df = pd.DataFrame(data)
                if 'product_name' in df.columns and 'total_revenue' in df.columns:
                    return ChartGenerator.generate_bar_chart(
                        df.head(10), 'product_name', 'total_revenue',
                        title="Product Performance",
                        orientation='h'
                    )
            
            elif result_type == 'category_analysis':
                df = pd.DataFrame(data)
                if 'category' in df.columns and 'total_revenue' in df.columns:
                    return ChartGenerator.generate_bar_chart(
                        df, 'category', 'total_revenue',
                        title="Category Performance"
                    )
            
            elif result_type in ['store_performance', 'underperforming_stores']:
                df = pd.DataFrame(data)
                if 'store' in df.columns and 'total_revenue' in df.columns:
                    return ChartGenerator.generate_bar_chart(
                        df, 'store', 'total_revenue',
                        title="Store Performance"
                    )
            
            elif result_type == 'rfm_segmentation':
                df = pd.DataFrame(data)
                if 'segment' in df.columns:
                    segment_counts = df['segment'].value_counts()
                    segment_df = pd.DataFrame({
                        'segment': segment_counts.index,
                        'count': segment_counts.values
                    })
                    return ChartGenerator.generate_pie_chart(
                        segment_df, 'segment', 'count',
                        title="Customer Segmentation"
                    )
            
            elif result_type == 'marketing_roi':
                if 'channels' in data:
                    df = pd.DataFrame(data['channels'])
                    if 'channel' in df.columns and 'roi' in df.columns:
                        return ChartGenerator.generate_bar_chart(
                            df, 'channel', 'roi',
                            title="Marketing Channel ROI"
                        )
            
            elif result_type == 'inventory_health':
                # Create a summary visualization
                health_data = data
                categories = ['Healthy', 'Overstock', 'Understock', 'Slow Moving']
                values = [
                    health_data.get('healthy_count', 0),
                    health_data.get('overstock_count', 0),
                    health_data.get('understock_count', 0),
                    health_data.get('slow_moving_count', 0)
                ]
                health_df = pd.DataFrame({
                    'status': categories,
                    'count': values
                })
                return ChartGenerator.generate_bar_chart(
                    health_df, 'status', 'count',
                    title="Inventory Health Status"
                )
            
            elif result_type == 'products_together':
                if isinstance(data, list) and len(data) > 0:
                    df = pd.DataFrame(data)
                    if 'frequency' in df.columns:
                        top_pairs = df.head(10)
                        top_pairs['pair'] = top_pairs['product_1'] + ' + ' + top_pairs['product_2']
                        return ChartGenerator.generate_bar_chart(
                            top_pairs, 'pair', 'frequency',
                            title="Top Product Pairs",
                            orientation='h'
                        )
            
        except Exception as e:
            print(f"Error generating chart: {e}")
            return None
        
        return None
    
    @staticmethod
    def chart_to_html(fig: go.Figure) -> str:
        """Convert Plotly figure to HTML string"""
        return fig.to_html(include_plotlyjs='cdn', div_id="chart")
    
    @staticmethod
    def chart_to_json(fig: go.Figure) -> str:
        """Convert Plotly figure to JSON"""
        return fig.to_json()

