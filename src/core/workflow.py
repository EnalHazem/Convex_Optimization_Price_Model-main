import numpy as np
from src.load_dataset import load_sample_dataset, load_from_csv
from src.core.check_data_convex import DatasetConvexityChecker
from src.core.optimizer import PricingModel
from src.visuals.visualizer import plot_separate_revenues, plot_dataset_revenue
# In src/core/workflow.py

from src.visuals.visualizer import (
    plot_separate_revenues,
    plot_dataset_revenue,
    plot_comparison_all_three
)

def run_workflow(dataset_path=None):

    #1. Load dataset
    print("\nStep 1: Loading dataset...")
    if dataset_path:
        prices, demands, min_price, max_price = load_from_csv(dataset_path)
    else:
        prices, demands, min_price, max_price = load_sample_dataset()

    # Plot dataset revenue
    plot_dataset_revenue(prices, demands)

    # 2. Check if it's convex
    print("\nStep 2: Checking dataset convexity...")
    checker = DatasetConvexityChecker(prices, demands)
    convexity_info = checker.check_curvature()
    print(f"Curvature: {convexity_info['curvature']}")

    # 3. Build model
    print("\nStep 3: Building optimization model...")
    model = PricingModel()
    model.min_price = min_price
    model.max_price = max_price
    model._build_model()

    # Use real dataset prices (sorted for plotting)
    prices_range = np.array(sorted(prices))

    # Use the model to compute revenue at these prices
    convex_revenue = model.calculate_convex_revenue(prices_range)


    # 4. Solve convex problem
    print("\nStep 4: Solving convex optimization problem...")
    optimal_price, optimal_revenue, final_demand, status = model.solve_convex()
    print(f"Status: {status}")

    if optimal_price is not None:
        print(f"Optimal Price: {optimal_price:.2f}")
        print(f"Optimal Revenue: {optimal_revenue:.2f}")
        print(f"Final Demand: {final_demand:.2f}")
    else:
        print("Could not find optimal solution.")

    # 5. Check cvxpy & hessian
    print("\nStep 5: Checking convexity with CVXPY and Hessian...")
    cvxpy_check = model.check_convexity_cvxpy()
    print(f"CVXPY conclusion: {cvxpy_check['conclusion']}")
    hessian_check = model.check_convexity_hessian()
    print(f"Hessian result: {hessian_check['result']}")


    # 6. Make it nonconvex
    print("\nStep 6: Making the model non-convex...")
    model._build_nonconvex_model()
    non_convex_revenue = model.calculate_non_convex_revenue(prices_range)

    #inside run_workflow

    # Step 7: Calculate the convex Data
    print("\nStep 7: Calculating Convex Bowl (Demo)...")
    model.restore_convex_model()  # Restore internal state

    # Calculate the convex data (Bowl)
    bowl_revenue = model.calculate_bowl_revenue(prices_range)

    # Also keep the restored hill data if needed, but we will plot the Bowl
    restored_revenue = model.calculate_convex_revenue(prices_range)

    # ... inside run_workflow ...

    # Step 8: Generating plots
    print("\nStep 8: Generating separate plots and combined comparison...")
    if optimal_price is not None:
        # Pass bowl_revenue to the separate plotter
        plot_separate_revenues(
            prices_range,
            convex_revenue,
            non_convex_revenue,
            bowl_revenue,  # <--- Passing the bowl data here
            optimal_price,
            optimal_revenue,
            save_dir='reports'
        )

        # (Keep the combined plotter call below this as it was...)
        plot_comparison_all_three(
            prices_range,
            convex_revenue,
            non_convex_revenue,
            bowl_revenue,
            optimal_price,
            optimal_revenue,
            save_path='reports/revenue_comparison_combined.png'
        )
