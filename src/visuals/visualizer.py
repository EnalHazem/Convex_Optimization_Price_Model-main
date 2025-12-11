import matplotlib.pyplot as plt
import seaborn as sns
import os
from scipy.spatial import ConvexHull


def plot_dataset_revenue(prices, demands, save_path='reports/dataset_revenue.png'):
    """
    Plots the revenue from the raw dataset (price * demand).
    """
    revenue = prices * demands
    
    # Sort by price for a continuous line plot
    sorted_indices = prices.argsort()
    sorted_prices = prices[sorted_indices]
    sorted_revenue = revenue[sorted_indices]
    
    fig, ax = plt.subplots(figsize=(12, 7))
    ax.plot(sorted_prices, sorted_revenue, marker='o', linestyle='-', label='Dataset Revenue')
    ax.set_xlabel('Price')
    ax.set_ylabel('Revenue')
    ax.set_title('Price vs. Revenue from Dataset')
    ax.legend()
    _save_plot(fig, save_path)
    print(f'Saved {save_path}')


def plot_comparison_all_three(prices, rev_convex, rev_nonconvex, rev_restored,
                              optimal_price, optimal_revenue, save_path='reports/revenue_comparison_combined.png'):
    fig, ax = plt.subplots(figsize=(12, 8))

    # 1. Plot the Original Concave Hill (Blue)
    ax.plot(prices, rev_convex, label='Original (Concave Hill)', color='blue', linewidth=3)

    # 2. Plot the Transformed Convex Bowl (Orange)
    # We use the "rev_nonconvex" data, which is now the Bowl
    ax.plot(prices, rev_nonconvex, label='Transformed (Convex Bowl)', color='orange', linewidth=3, linestyle='--')

    # 3. Add a zero line for reference
    ax.axhline(0, color='black', linewidth=1, alpha=0.5)

    # 4. Highlight the Optimal Points
    # Peak of the Hill
    if optimal_price is not None:
        ax.scatter([optimal_price], [optimal_revenue], color='blue', s=100, zorder=5,
                   label=f'Max Revenue: ${optimal_revenue:.2f}')

        # Bottom of the Bowl (Same price, negative revenue)
        ax.scatter([optimal_price], [-optimal_revenue], color='orange', s=100, zorder=5,
                   label=f'Min Negative: ${-optimal_revenue:.2f}')

    ax.set_xlabel('Price ($)', fontsize=12)
    ax.set_ylabel('Revenue ($)', fontsize=12)
    ax.set_title('Demonstration: Concave Maximization vs. Convex Minimization', fontsize=14)
    ax.legend(loc='best')
    ax.grid(True, alpha=0.3)

    _save_plot(fig, save_path)
    print(f'Saved Demo Plot: {save_path}')


def plot_separate_revenues(prices, rev_convex, rev_nonconvex, rev_restored, optimal_price, optimal_revenue, save_dir='reports'):
    # Plot 1: Convex Revenue
    fig1, ax1 = plt.subplots(figsize=(12, 7))
    ax1.plot(prices, rev_convex, label='Convex Revenue', linewidth=2)
    if optimal_price is not None:
        ax1.scatter([optimal_price], [optimal_revenue], color='red', s=100, label=f'Optimal Price: ${optimal_price:.2f}', zorder=5)
    ax1.set_xlabel('Price')
    ax1.set_ylabel('Revenue')
    ax1.set_title('Price vs. Convex Revenue')
    ax1.legend()
    _save_plot(fig1, os.path.join(save_dir, 'convex_revenue.png'))

    # Plot 2: Non-Convex Revenue
    fig2, ax2 = plt.subplots(figsize=(12, 7))
    ax2.plot(prices, rev_nonconvex, '--', label='Non-Convex Revenue', linewidth=2)
    ax2.set_xlabel('Price')
    ax2.set_ylabel('Revenue')
    ax2.set_title('Price vs. Non-Convex Revenue')
    ax2.legend()
    _save_plot(fig2, os.path.join(save_dir, 'nonconvex_revenue.png'))

    # Plot 3: Restored Convex Revenue
    fig3, ax3 = plt.subplots(figsize=(12, 7))
    ax3.plot(prices, rev_restored, ':', label='Restored Convex Revenue', linewidth=2)
    ax3.set_xlabel('Price')
    ax3.set_ylabel('Revenue')
    ax3.set_title('Price vs. Restored Convex Revenue')
    ax3.legend()
    _save_plot(fig3, os.path.join(save_dir, 'restored_convex_revenue.png'))

    # Add this import at the top
    from scipy.spatial import ConvexHull

    def plot_convex_hull(prices, demands, save_path='reports/convex_hull_check.png'):
        """
        Plots the raw data points and wraps them in a Convex Hull (Red Polygon).
        """
        revenue = prices * demands
        points = np.column_stack((prices, revenue))

        # Compute Hull
        try:
            hull = ConvexHull(points)
        except:
            print("Could not compute convex hull for plotting.")
            return

        fig, ax = plt.subplots(figsize=(10, 6))

        # 1. Plot Data Points
        ax.plot(prices, revenue, 'o', color='blue', label='Data Points')

        # 2. Plot the Hull (Rubber Band)
        # We loop through the simpleces (the lines connecting the outer points)
        for simplex in hull.simplices:
            ax.plot(points[simplex, 0], points[simplex, 1], 'r-', linewidth=2,
                    label='Convex Hull' if 'Convex Hull' not in [l.get_label() for l in ax.get_lines()] else "")

        # 3. Highlight Hull Vertices
        ax.plot(points[hull.vertices, 0], points[hull.vertices, 1], 'r*', markersize=12, label='Hull Vertices')

        ax.set_title(f'Convex Hull Geometric Check\n(Rubber Band should wrap all points)', fontsize=14)
        ax.set_xlabel('Price')
        ax.set_ylabel('Revenue')
        ax.legend()
        ax.grid(True, alpha=0.3)

        _save_plot(fig, save_path)
        print(f"Saved {save_path}")


def _save_plot(fig, save_path):
    out_dir = os.path.dirname(save_path)
    if out_dir and not os.path.exists(out_dir):
        os.makedirs(out_dir)
    fig.savefig(save_path, dpi=300, bbox_inches='tight')
    plt.close(fig)

