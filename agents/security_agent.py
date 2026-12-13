import ast


class SecurityVulnerabilityAgent:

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
                "recommendation": "Fix the syntax error before security analysis."
            }]

        

        for node in ast.walk(tree):

            # SQL Injection
            if isinstance(node, ast.Assign):

                if self.is_sql_concatenation(node.value):

                    findings.append({
                        "type": "SQL Injection",
                        "severity": "HIGH",
                        "line": node.lineno,
                        "message": (
                            "SQL query appears to be constructed using "
                            "string concatenation."
                        ),
                        "recommendation": (
                            "Use parameterized queries or prepared "
                            "statements instead of string concatenation."
                        )
                    })
                        # XSS Detection
            if isinstance(node, ast.Assign):

                if self.is_xss_pattern(node.value):

                    findings.append({
                        "type": "Cross-Site Scripting (XSS)",
                        "severity": "HIGH",
                        "line": node.lineno,
                        "message": (
                            "User-controlled input appears to be "
                            "inserted directly into HTML content."
                        ),
                        "recommendation": (
                            "Escape or sanitize untrusted input before "
                            "rendering it as HTML."
                        )
                    })
            # Hardcoded Secrets
            if isinstance(node, ast.Assign):
            
                if self.is_hardcoded_secret(node):
            
                    findings.append({
                        "type": "Hardcoded Secret",
                        "severity": "HIGH",
                        "line": node.lineno,
                        "message": (
                            "A sensitive credential appears to be "
                            "hardcoded in the source code."
                        ),
                        "recommendation": (
                            "Store secrets in environment variables "
                            "or a secure secret manager."
                        )
                    })

                        # Insecure Authentication
            if isinstance(node, ast.If):

                if self.is_weak_password_check(node.test):

                    findings.append({
                        "type": "Insecure Authentication",
                        "severity": "HIGH",
                        "line": node.lineno,
                        "message": (
                            "Password appears to be compared or handled "
                            "using an insecure plaintext value."
                        ),
                        "recommendation": (
                            "Use secure password hashing and verification "
                            "instead of plaintext password comparison."
                        )
                    })

                        # CSRF Detection
            if isinstance(node, ast.FunctionDef):

                if self.is_state_changing_route(node):

                    findings.append({
                        "type": "Cross-Site Request Forgery (CSRF)",
                        "severity": "MEDIUM",
                        "line": node.lineno,
                        "message": (
                            "A state-changing endpoint appears to lack "
                            "explicit CSRF protection."
                        ),
                        "recommendation": (
                            "Use CSRF tokens or another appropriate "
                            "anti-CSRF mechanism for state-changing requests."
                        )
                    })

                        # Broken Access Control
            if isinstance(node, ast.FunctionDef):

                if self.is_missing_authorization(node):

                    findings.append({
                        "type": "Broken Access Control",
                        "severity": "HIGH",
                        "line": node.lineno,
                        "message": (
                            "A sensitive endpoint appears to perform "
                            "an operation without an authorization check."
                        ),
                        "recommendation": (
                            "Enforce server-side authorization and verify "
                            "user permissions before sensitive operations."
                        )
                    })

        return findings

    def is_sql_concatenation(self, node):

    # Normal string concatenation
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):

            text = self.extract_strings(node)

            if any(
                keyword in text.lower()
                for keyword in [
                    "select",
                    "insert",
                    "update",
                    "delete"
                ]
            ):
                return True

        # F-string SQL construction
        if isinstance(node, ast.JoinedStr):

            text = ""

            for value in node.values:
                if isinstance(value, ast.Constant):
                    if isinstance(value.value, str):
                        text += value.value

            if any(
                keyword in text.lower()
                for keyword in [
                    "select",
                    "insert",
                    "update",
                    "delete"
                ]
            ):
                return True

        return False


    def is_xss_pattern(self, node):

        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):

            text = self.extract_strings(node).lower()

            html_keywords = [
                "<html",
                "<h1",
                "<h2",
                "<div",
                "<p",
                "<script"
            ]

            if any(keyword in text for keyword in html_keywords):
                return True

        return False

    def is_hardcoded_secret(self, node):

        secret_keywords = [
            "password",
            "passwd",
            "api_key",
            "apikey",
            "secret_key",
            "secret",
            "token"
        ]

        for target in node.targets:

            if isinstance(target, ast.Name):

                variable_name = target.id.lower()

                if any(
                    keyword in variable_name
                    for keyword in secret_keywords
                ):

                    if isinstance(node.value, ast.Constant):
                        if isinstance(node.value.value, str):
                            return True

        return False


    def is_weak_password_check(self, node):

        if isinstance(node, ast.Compare):

            left = node.left

            if isinstance(left, ast.Name):
                variable_name = left.id.lower()

                if "password" in variable_name:

                    for comparator in node.comparators:

                        if isinstance(comparator, ast.Constant):
                            if isinstance(comparator.value, str):
                                return True

        return False

    def is_state_changing_route(self, node):

        for decorator in node.decorator_list:

            if isinstance(decorator, ast.Call):

                if isinstance(decorator.func, ast.Attribute):

                    if decorator.func.attr == "route":

                        for keyword in decorator.keywords:

                            if keyword.arg == "methods":

                                if isinstance(keyword.value, (ast.List, ast.Tuple)):

                                    for method in keyword.value.elts:

                                        if isinstance(method, ast.Constant):

                                            if method.value in [
                                                "POST",
                                                "PUT",
                                                "DELETE",
                                                "PATCH"
                                            ]:
                                                return True

        return False

    def is_missing_authorization(self, node):

        function_name = node.name.lower()

        sensitive_keywords = [
            "admin",
            "delete",
            "remove",
            "update",
            "transfer",
            "manage"
        ]

        is_sensitive = any(
            keyword in function_name
            for keyword in sensitive_keywords
        )

        if not is_sensitive:
            return False

        authorization_keywords = [
            "authorize",
            "authorization",
            "permission",
            "role",
            "is_admin",
            "current_user"
        ]

        source = ast.unparse(node).lower()

        for keyword in authorization_keywords:

            if keyword in source:
                return False

        return True

    def extract_strings(self, node):

        if isinstance(node, ast.Constant):
            if isinstance(node.value, str):
                return node.value

        if isinstance(node, ast.BinOp):
            left = self.extract_strings(node.left)
            right = self.extract_strings(node.right)

            return left + " " + right

        return ""