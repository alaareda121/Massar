"""
code_validator.py - Validates user code and provides detailed feedback
"""

import ast
import sys
from io import StringIO


class CodeValidator:
    """Validates user code against test cases and expected concepts"""

    def validate(self, user_code, test_cases, expected_concepts):
        """
        Validate user code

        Args:
            user_code: str - the code written by the user
            test_cases: list of dict - [{"input": value, "expected": value}]
            expected_concepts: list of str - ["function", "loop", "conditional"]

        Returns:
            dict with score, passed_tests, errors, suggestions
        """
        result = {
            "score": 0,
            "passed_tests": 0,
            "total_tests": len(test_cases),
            "errors": [],
            "suggestions": [],
            "concepts_found": [],
            "concepts_missing": []
        }

        if expected_concepts is None:
            expected_concepts = []

        # 1. Syntax check
        try:
            ast.parse(user_code)
        except SyntaxError as e:
            result["errors"].append(f"Syntax error at line {e.lineno}: {e.msg}")
            result["score"] = 20
            return result

        # 2. Check for required concepts
        code_lower = user_code.lower()
        for concept in expected_concepts:
            if concept.lower() in code_lower:
                result["concepts_found"].append(concept)
            else:
                result["concepts_missing"].append(concept)

        # 3. Run test cases
        try:
            namespace = {}
            exec(user_code, namespace)

            # Find the main function (last defined function)
            functions = [name for name, obj in namespace.items()
                        if callable(obj) and not name.startswith('_')]

            if not functions:
                result["errors"].append("No function found. Wrap your code in a function.")
                result["score"] = 20
                return result

            main_func = namespace[functions[-1]]

            for test in test_cases:
                try:
                    # Capture stdout if needed
                    old_stdout = sys.stdout
                    sys.stdout = StringIO()

                    output = main_func(test["input"])

                    sys.stdout = old_stdout

                    if output == test["expected"]:
                        result["passed_tests"] += 1
                    else:
                        result["errors"].append(
                            f"Test failed: input={test['input']}, "
                            f"got={output}, expected={test['expected']}"
                        )
                except Exception as e:
                    result["errors"].append(f"Runtime error: {str(e)}")

        except Exception as e:
            result["errors"].append(f"Execution error: {str(e)}")
            result["score"] = 20
            return result

        # 4. Calculate score
        test_score = (result["passed_tests"] / result["total_tests"]) * 60 if result["total_tests"] > 0 else 60
        concept_score = (len(result["concepts_found"]) / len(expected_concepts)) * 20 if expected_concepts else 20
        quality_score = self._check_code_quality(user_code)

        result["score"] = min(100, test_score + concept_score + quality_score)

        # 5. Generate suggestions
        if result["concepts_missing"]:
            result["suggestions"].append(
                f"Missing concepts: {', '.join(result['concepts_missing'])}. "
                "Review these before moving on."
            )

        if result["score"] < 70:
            result["suggestions"].append(
                "Break the problem into smaller steps and test each step individually."
            )

        return result

    def _check_code_quality(self, code):
        """Basic code quality checks (no AI)"""
        score = 0

        # Has docstring?
        if '"""' in code or "'''" in code:
            score += 5

        # Has comments?
        lines = code.split('\n')
        comments = sum(1 for line in lines if line.strip().startswith('#'))
        if comments > 0:
            score += 5

        # Has meaningful variable names (not just x, y, z)
        single_letters = ['x', 'y', 'z', 'a', 'b', 'c', 'i', 'j', 'k']
        has_meaningful = False
        try:
            tree = ast.parse(code)
            for node in ast.walk(tree):
                if isinstance(node, ast.Name):
                    if node.id not in single_letters and len(node.id) > 1:
                        has_meaningful = True
                        break
        except:
            pass
        if has_meaningful:
            score += 5

        # Reasonable line length
        long_lines = sum(1 for line in lines if len(line) > 100)
        if long_lines == 0:
            score += 5

        return score