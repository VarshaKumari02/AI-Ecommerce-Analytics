import matplotlib
matplotlib.use('Agg')  # Non-interactive backend
import matplotlib.pyplot as plt
import io
import base64
import numpy as np
from typing import List, Dict, Any, Optional

def generate_chart_base64(
    chart_type: str, 
    data: List[Dict[str, Any]], 
    x_column: Optional[str] = None, 
    y_columns: Optional[List[str]] = None
) -> Optional[str]:
    """
    Generates a Matplotlib chart based on the provided data and returns it as a base64 encoded PNG string.
    Supports Bar Chart, Line Chart, Multi-Line Chart, and Pie Chart.
    """
    if not data or not chart_type or chart_type == "Table":
        return None

    # Get all keys from the first record
    first_row = data[0]
    all_keys = list(first_row.keys())

    # 1. Infer X Column if not provided or invalid
    if not x_column or x_column not in all_keys:
        # Prefer the first key that is not numeric, or fallback to the very first key
        non_numeric_keys = [
            k for k in all_keys 
            if not isinstance(first_row[k], (int, float, complex)) or isinstance(first_row[k], bool)
        ]
        x_column = non_numeric_keys[0] if non_numeric_keys else all_keys[0]

    # 2. Infer Y Columns if not provided or invalid
    if not y_columns:
        # Grab all numeric keys other than the X column
        y_columns = [
            k for k in all_keys 
            if k != x_column and isinstance(first_row[k], (int, float, complex)) and not isinstance(first_row[k], bool)
        ]
        # Fallback to the second key if no numeric columns found
        if not y_columns and len(all_keys) > 1:
            y_columns = [all_keys[1]]

    # Ensure y_columns are actually present in the data keys
    y_columns = [col for col in y_columns if col in all_keys]

    if not y_columns:
        return None

    # Prepare data points
    # Format labels to be concise if they are strings
    x_labels = []
    for row in data:
        val = row.get(x_column)
        if val is None:
            label = "None"
        elif isinstance(val, (int, float)):
            label = str(val)
        else:
            label = str(val)
            if len(label) > 18:
                label = label[:15] + "..."
        x_labels.append(label)

    # Set modern ggplot style
    plt.style.use('ggplot')
    
    # Modern, cohesive color palette
    colors = ['#6366f1', '#10b981', '#3b82f6', '#f59e0b', '#ec4899', '#8b5cf6', '#06b6d4']
    
    fig, ax = plt.subplots(figsize=(8, 4.5))

    try:
        if chart_type == "Bar Chart":
            n_rows = len(data)
            n_cols = len(y_columns)
            indices = np.arange(n_rows)
            width = 0.6 / n_cols if n_cols > 0 else 0.6
            
            for i, col in enumerate(y_columns):
                # Ensure all values are numeric floats or 0
                y_vals = []
                for row in data:
                    val = row.get(col)
                    try:
                        y_vals.append(float(val) if val is not None else 0.0)
                    except (ValueError, TypeError):
                        y_vals.append(0.0)
                
                ax.bar(
                    indices + i * width, 
                    y_vals, 
                    width, 
                    label=col.replace('_', ' ').title(), 
                    color=colors[i % len(colors)]
                )
            
            ax.set_xticks(indices + width * (n_cols - 1) / 2)
            ax.set_xticklabels(x_labels, rotation=30, ha='right', fontsize=9)

        elif chart_type in ["Line Chart", "Multi-Line Chart"]:
            for i, col in enumerate(y_columns):
                y_vals = []
                for row in data:
                    val = row.get(col)
                    try:
                        y_vals.append(float(val) if val is not None else 0.0)
                    except (ValueError, TypeError):
                        y_vals.append(0.0)
                
                ax.plot(
                    x_labels, 
                    y_vals, 
                    marker='o', 
                    linewidth=2.5, 
                    label=col.replace('_', ' ').title(), 
                    color=colors[i % len(colors)]
                )
            ax.set_xticklabels(x_labels, rotation=30, ha='right', fontsize=9)

        elif chart_type == "Pie Chart":
            # Pie charts only make sense for a single numeric series
            col = y_columns[0]
            y_vals = []
            for row in data:
                val = row.get(col)
                try:
                    y_vals.append(float(val) if val is not None else 0.0)
                except (ValueError, TypeError):
                    y_vals.append(0.0)

            # Draw pie
            wedges, texts, autotexts = ax.pie(
                y_vals, 
                labels=x_labels, 
                autopct='%1.1f%%', 
                colors=colors[:len(y_vals)], 
                startangle=140,
                textprops=dict(color="black")
            )
            # Make percentages readable inside the slices
            for autotext in autotexts:
                autotext.set_fontsize(9)
                autotext.set_weight('bold')
            ax.axis('equal')  # Equal aspect ratio

        else:
            plt.close(fig)
            return None

        # Style annotations
        title_text = f"{chart_type} of {', '.join(y_columns)} by {x_column}".replace('_', ' ').title()
        ax.set_title(title_text, fontsize=12, fontweight='bold', pad=15, color='#1e293b')
        ax.set_xlabel(x_column.replace('_', ' ').title(), fontsize=10, fontweight='bold', labelpad=8, color='#475569')
        
        if len(y_columns) == 1:
            ax.set_ylabel(y_columns[0].replace('_', ' ').title(), fontsize=10, fontweight='bold', labelpad=8, color='#475569')
        else:
            ax.set_ylabel("Values", fontsize=10, fontweight='bold', labelpad=8, color='#475569')

        if chart_type != "Pie Chart" and len(y_columns) > 1:
            ax.legend(frameon=True, facecolor='white', edgecolor='#e2e8f0', loc='upper right')

        plt.tight_layout()

        # Save to buffer
        buf = io.BytesIO()
        plt.savefig(buf, format='png', dpi=150, bbox_inches='tight', transparent=True)
        buf.seek(0)
        img_base64 = base64.b64encode(buf.read()).decode('utf-8')
        plt.close(fig)
        return img_base64

    except Exception as e:
        plt.close(fig)
        # Fallback in case of exceptions during plotting
        print(f"Chart plotting failed: {e}")
        return None
