import cvxpy as cp
import sympy as sp
import numpy as np
from ..config import Params as ConfigParams


class PricingModel:

    def __init__(self):
        self.alpha = ConfigParams.ALPHA
        self.beta = ConfigParams.BETA
        self.max_capacity = ConfigParams.MAX_CAPACITY
        self.cost_per_unit = ConfigParams.COST_PER_UNIT
        self.min_profit_margin = ConfigParams.MIN_PROFIT_MARGIN

        self.min_price = None
        self.max_price = None

        self.price = cp.Variable(pos=True, name="Price")
        self.demand = None
        self.problem = None

    def _build_model(self):
        #Build the standard Concave Model (The Hill)
        self.demand = self.alpha - self.beta * self.price

        revenue = (self.alpha * self.price) - (self.beta * cp.power(self.price, 2))

        constraints = [
            self.demand <= self.max_capacity,
            self.price <= self.max_price,
            self.price >= self.min_price,
            self.demand >= 0
        ]

        self.problem = cp.Problem(cp.Maximize(revenue), constraints)

    def solve_convex(self):
        #solves the problem safely
        if self.problem is None:
            print("Building Model...")
            self._build_model()

        try:
            self.problem.solve()

            if self.price.value is None:
                print(f"Solver ran but found no solution. Status: {self.problem.status}")
                return [None, None, None, self.problem.status]

            final_demand = self.alpha - self.beta * self.price.value
            print(f"Convex Problem Solved Successfully")
            return [self.price.value, self.problem.value, final_demand, self.problem.status]

        except cp.error.SolverError:
            print("Solver Failed.")
            return [None, None, None, "Failed"]

    def check_convexity_cvxpy(self):
        revenue = self.alpha * self.price - self.beta * cp.power(self.price, 2)
        curvature = str(revenue.curvature)

        info = {
            'curvature': curvature,
            'justification': "",
            'conclusion': ""
        }

        if curvature == 'CONCAVE':
            info['justification'] = f"The second derivative is negative. This indicates a concave function."
            info['conclusion'] = "The function is **Concave**, guaranteeing a global maximum."
        elif curvature == 'CONVEX':
            info['justification'] = f"The second derivative is positive."
            info['conclusion'] = "The function is **Convex**, suitable for minimization only."
        else:
            info['conclusion'] = f"Curvature is {curvature}"

        return info

    def check_convexity_hessian(self):
        #check convexity using hessian mtx
        hessian = -2 * self.beta

        print("HESSIAN MATRIX ANALYSIS")
        print(f"Revenue Function: R(p) = {self.alpha}p - {self.beta}p²")

        if hessian < 0:
            print(f"Result: CONCAVE (Hessian = {hessian} < 0)")
            result = "CONCAVE"
        elif hessian > 0:
            print(f"Result: CONVEX (Hessian = {hessian} > 0)")
            result = "CONVEX"
        else:
            print(f"Result: LINEAR (Hessian = 0)")
            result = "LINEAR"

        return {
            'method': 'Hessian Matrix',
            'hessian_value': hessian,
            'result': result
        }

    def _build_nonconvex_model(self):

        #build s-shape non convex model
        self.demand = self.alpha - self.beta * self.price

        # 1. Base Revenue (Hill)
        base_revenue = self.alpha * self.price - self.beta * cp.power(self.price, 2)

        # 2. Non-Convex Distortion (S-Shape)
        nonconvex_term = 0.05 * cp.power(self.price, 3)

        revenue = base_revenue + nonconvex_term

        constraints = [
            self.demand <= self.max_capacity,
            self.price <= self.max_price,
            self.price >= self.min_price,
            self.demand >= 0
        ]

        self.problem = cp.Problem(cp.Maximize(revenue), constraints)
        print("NON-CONVEX Model Built (S-Shape)")

    def restore_convex_model(self):
        self._build_model()
        print("Convex Model Restored.")

    def calculate_convex_revenue(self, prices_array):
        demand = self.alpha - self.beta * prices_array
        return prices_array * demand

    def calculate_non_convex_revenue(self, prices_array):
        #Calculates data for S-Shape
        convex_revenue = self.calculate_convex_revenue(prices_array)
        nonconvex_term = 0.05 * np.power(prices_array, 3)
        return convex_revenue + nonconvex_term

    def calculate_bowl_revenue(self, prices_array):
       #calc data for convex
        convex_revenue = self.calculate_convex_revenue(prices_array)
        return -1 * convex_revenue