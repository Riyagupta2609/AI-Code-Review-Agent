import ast


class CodeAnalysisAgent:

    def analyze(self, code):
        findings = []

        try:
            tree = ast.parse(code)
        except SyntaxError as e:
            return [{
                "type": "Syntax Error",
                "severity": "HIGH",
                "line": e.lineno,
                "message": e.msg,
                "recommendation": "Fix the syntax error before code analysis."
            }]

        # -------------------------------------------------
        # 1. Check print statements
        # -------------------------------------------------
        for node in ast.walk(tree):

            if isinstance(node, ast.Call):
                if isinstance(node.func, ast.Name):
                    if node.func.id == "print":
                        findings.append({
                            "type": "Debug Statement",
                            "severity": "LOW",
                            "line": node.lineno,
                            "message": "Print statement found in source code.",
                            "recommendation": "Remove debugging print statements or use proper logging."
                        })

            # -------------------------------------------------
            # 2. Check broad except
            # -------------------------------------------------
            if isinstance(node, ast.ExceptHandler):
                if node.type is None:
                    findings.append({
                        "type": "Broad Exception Handling",
                        "severity": "MEDIUM",
                        "line": node.lineno,
                        "message": "A bare except block catches all exceptions.",
                        "recommendation": "Catch specific exception types instead."
                    })

            # -------------------------------------------------
            # 3. Check long functions
            # -------------------------------------------------
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):

                if hasattr(node, "end_lineno") and node.end_lineno:

                    function_length = (
                        node.end_lineno - node.lineno + 1
                    )

                    if function_length > 20:
                        findings.append({
                            "type": "Long Function",
                            "severity": "MEDIUM",
                            "line": node.lineno,
                            "message": (
                                f"Function '{node.name}' contains "
                                f"{function_length} lines."
                            ),
                            "recommendation": (
                                "Break the function into smaller, "
                                "focused functions."
                            )
                        })

        # -------------------------------------------------
        # 4. Check deep nesting
        # -------------------------------------------------

        class NestingVisitor(ast.NodeVisitor):

            def __init__(self):
                self.depth = 0
                self.findings = []

            def check_nesting(self, node):

                if self.depth >= 4:
                    self.findings.append({
                        "type": "Deep Nesting",
                        "severity": "MEDIUM",
                        "line": node.lineno,
                        "message": (
                            f"Code is nested to depth {self.depth + 1}."
                        ),
                        "recommendation": (
                            "Reduce nested conditions or loops by "
                            "extracting logic into separate functions."
                        )
                    })

            def visit_If(self, node):
                self.depth += 1

                self.check_nesting(node)

                self.generic_visit(node)

                self.depth -= 1

            def visit_For(self, node):
                self.depth += 1

                self.check_nesting(node)

                self.generic_visit(node)

                self.depth -= 1

            def visit_While(self, node):
                self.depth += 1

                self.check_nesting(node)

                self.generic_visit(node)

                self.depth -= 1

        visitor = NestingVisitor()
        visitor.visit(tree)

        findings.extend(visitor.findings)

        # -------------------------------------------------
        # Sort findings by line number
        # -------------------------------------------------

        findings.sort(key=lambda x: x.get("line", 0))

        return findings