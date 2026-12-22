"""
Automated tests: verify the API layer returns correct values computed from
the real dataset, and that pages render.

Run with:  python manage.py test
"""
import json

from django.test import TestCase, Client

from analytics.models import SalesTransaction


class TestData(TestCase):
    """Load a small, known subset of the real dataset for API tests."""

    @classmethod
    def setUpTestData(cls):
        # Real rows taken verbatim from dataset/retail_sales_dataset.csv
        rows = [
            (1, "2023-11-24", "CUST001", "Male", 34, "Beauty", 3, 50, 150),
            (2, "2023-02-27", "CUST002", "Female", 26, "Clothing", 2, 500, 1000),
            (3, "2023-01-13", "CUST003", "Male", 50, "Electronics", 1, 30, 30),
            (4, "2023-05-21", "CUST004", "Male", 37, "Clothing", 1, 500, 500),
            (5, "2023-05-06", "CUST005", "Male", 30, "Beauty", 2, 50, 100),
        ]
        for r in rows:
            SalesTransaction.objects.create(
                transaction_id=r[0], date=r[1], customer_id=r[2], gender=r[3],
                age=r[4], product_category=r[5], quantity=r[6],
                price_per_unit=r[7], total_amount=r[8],
            )

    def setUp(self):
        self.client = Client()

    def test_kpi_api(self):
        res = self.client.get("/api/kpi/")
        data = json.loads(res.content)
        self.assertEqual(data["total_revenue"], 1780)
        self.assertEqual(data["total_transactions"], 5)
        self.assertEqual(data["avg_transaction_value"], 356.0)
        self.assertEqual(data["total_customers"], 5)
        self.assertEqual(data["total_quantity"], 9)

    def test_kpi_api_date_filter(self):
        res = self.client.get("/api/kpi/?start=2023-05-01&end=2023-05-31")
        data = json.loads(res.content)
        self.assertEqual(data["total_revenue"], 600)
        self.assertEqual(data["total_transactions"], 2)

    def test_dashboard_api_structure(self):
        res = self.client.get("/api/dashboard/")
        data = json.loads(res.content)
        for key in ("kpis", "monthly", "quarterly", "categories", "gender",
                    "age_groups", "statistics", "correlation", "insights"):
            self.assertIn(key, data)
        self.assertEqual(data["monthly"]["labels"], ["2023-01", "2023-02", "2023-05", "2023-11"])
        self.assertEqual(data["correlation"]["columns"], ["Age", "Quantity", "Price per Unit", "Total Amount"])

    def test_monthly_sales_api(self):
        res = self.client.get("/api/monthly-sales/")
        data = json.loads(res.content)
        self.assertEqual(data["monthly"]["revenue"], [30, 1000, 600, 150])

    def test_category_api(self):
        res = self.client.get("/api/category-performance/")
        data = json.loads(res.content)
        by_cat = {r["category"]: r["revenue"] for r in data["rows"]}
        self.assertEqual(by_cat, {"Clothing": 1500, "Beauty": 250, "Electronics": 30})

    def test_demographics_api(self):
        res = self.client.get("/api/demographics/")
        data = json.loads(res.content)
        self.assertEqual(data["gender"]["labels"], ["Female", "Male"])
        self.assertEqual(data["gender"]["revenue"], [1000, 780])

    def test_transactions_api_search_and_pagination(self):
        res = self.client.get("/api/transactions/?page_size=2&page=1")
        data = json.loads(res.content)
        self.assertEqual(data["total"], 5)
        self.assertEqual(len(data["rows"]), 2)

        res = self.client.get("/api/transactions/?search=Female")
        data = json.loads(res.content)
        self.assertEqual(data["total"], 1)
        self.assertEqual(data["rows"][0]["customer_id"], "CUST002")

    def test_transactions_api_sort(self):
        res = self.client.get("/api/transactions/?sort=total_amount&order=desc")
        data = json.loads(res.content)
        amounts = [r["total_amount"] for r in data["rows"]]
        self.assertEqual(amounts, sorted(amounts, reverse=True))

    def test_csv_export(self):
        res = self.client.get("/api/export/csv/")
        self.assertEqual(res.status_code, 200)
        self.assertIn("text/csv", res["Content-Type"])
        lines = res.content.decode().strip().split("\n")
        self.assertEqual(len(lines), 6)  # header + 5 rows
        self.assertTrue(lines[0].startswith("Transaction ID"))

    def test_data_quality_api(self):
        res = self.client.get("/api/data-quality/")
        data = json.loads(res.content)
        # The real dataset must pass validation
        self.assertTrue(data["is_valid"])

    def test_pages_render(self):
        for url in ("/", "/sales/", "/customers/", "/products/", "/insights/",
                    "/data-explorer/", "/data-pipeline/"):
            res = self.client.get(url)
            self.assertEqual(res.status_code, 200, f"page failed: {url}")
            self.assertContains(res, "Retail Analytics")
