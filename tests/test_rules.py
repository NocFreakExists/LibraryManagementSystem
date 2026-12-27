import unittest
from datetime import date
from decimal import Decimal
from rules import borrowing_limit, validate_issue, overdue_fine, nonnegative_amount

class RulesTests(unittest.TestCase):
    def setUp(self):
        self.student={"status":"Active"}
        self.book={"book_id":"B1","available_copies":1}

    def test_class_limits(self):
        self.assertEqual(borrowing_limit(8,2,3),2)
        self.assertEqual(borrowing_limit(9,2,3),3)

    def test_valid_issue(self):
        validate_issue(self.student,self.book,[],2)

    def test_blocked_student(self):
        with self.assertRaises(ValueError):
            validate_issue({"status":"Blocked"},self.book,[],2)

    def test_no_stock(self):
        with self.assertRaises(ValueError):
            validate_issue(self.student,{"book_id":"B1","available_copies":0},[],2)

    def test_limit(self):
        with self.assertRaises(ValueError):
            validate_issue(self.student,self.book,[{"book_id":"B2"}],1)

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            validate_issue(self.student,self.book,[{"book_id":"B1"}],2)

    def test_grace(self):
        self.assertEqual(overdue_fine(date(2026,1,1),date(2026,1,5),2,"2.50"),(2,Decimal("5.00")))

    def test_early_return(self):
        self.assertEqual(overdue_fine(date(2026,1,5),date(2026,1,1),0,"2"),(0,Decimal("0")))

    def test_amounts(self):
        self.assertEqual(nonnegative_amount("12.50"),Decimal("12.50"))
        for value in ("-1","NaN","Infinity","abc"):
            with self.assertRaises(ValueError):
                nonnegative_amount(value)

if __name__ == "__main__":
    unittest.main()
