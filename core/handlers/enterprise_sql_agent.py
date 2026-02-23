"""
    Enterprise SQL Agent (OOP Version)

    Implements:
        - SQLite/PostgreSQL integration
        - Schema extraction
        - Dynamic table/column discovery
        - Mandatory LIMIT enforcement
        - SQL parsing validation
        - Sample data extraction (LOVs)
        - Safe execution
        - Query validation
        - Retry logic
"""

import sqlparse # It is used to converts a raw SQL string into a structured, machine-understandable format.
from sqlparse.sql import Identifier # Identifies identifiers (tables, columns)
from sqlparse.tokens import Keyword # Identifies Keyword (SELECT, FROM, WHERE , etc.)
from sqlalchemy import inspect # Used for dynamic schema extraction (table and column discovery).
from langchain_openai import ChatOpenAI  # LLM wrapper to generate SQL.
from langchain_community.utilities import SQLDatabase  # LangChain abstraction over SQLAlchemy and used to execute queries and extract schema.
from langchain_core.prompts import PromptTemplate # Used to build structured SQL prompt.
from sqlalchemy import create_engine # Direct DB access for LOV extraction and sample rows.
from pydantic import SecretStr # Securely wraps API key (prevents accidental logging).
from core.evaluation.observability import langfuse # Used to implement Observability and monitoring Structured LLM.
from typing import Dict, Any
from core.constants import CommonConstants

class EnterpriseSQLAgent:

    # ==================================================
    # Constructor
    # ==================================================

    def __init__(self, db_uri: str,
                 model_name: str,
                 temperature: float,
                 api_key: str):

        # Initialize LLM
        self.llm = ChatOpenAI(
            model=model_name,
            temperature=temperature,
            api_key=SecretStr(api_key),
        )

        # Initialize database connection
        self.db = SQLDatabase.from_uri(db_uri)
        self.engine = create_engine(db_uri)

        # SQLAlchemy Inspector (for dynamic schema extraction)
        self.inspector = inspect(self.engine)

        # Prompt Template
        self.prompt_template = PromptTemplate(
            input_variables=["schema", "question"],
            template="""
                        You are a SQL expert.
            
                        Database Schema:
                        {schema}
            
                        Generate a SAFE SQL SELECT query for:
                        {question}
            
                        Rules:
                        - Only SELECT allowed.
                        - Use only existing tables and columns.
                        - Add LIMIT 100 if not aggregation.
                        Return only SQL.
                    """
        )

        self.constants = CommonConstants()
    # ==================================================
    # Extract Schema
    # ==================================================

    def _extract_schema(self):
        return self.db.get_table_info()

    # ==================================================
    # Dynamic Table Discovery
    # ==================================================

    def _get_allowed_tables(self):
        return self.inspector.get_table_names()

    # ==================================================
    # Dynamic Column Discovery
    # ==================================================

    def _get_allowed_columns(self):
        table_columns = {}

        for table in self._get_allowed_tables():
            columns = self.inspector.get_columns(table)
            table_columns[table] = [col["name"] for col in columns]

        return table_columns

    # ==================================================
    # SQL Parsing & Basic Validation
    # ==================================================

    @staticmethod
    def _parse_and_validate_sql(query: str):

        parsed = sqlparse.parse(query)

        if not parsed:
            return False, "Invalid SQL structure"

        statement = parsed[0]

        # Only SELECT allowed
        if statement.get_type() != "SELECT":
            return False, "Only SELECT queries are allowed"

        # Check forbidden keywords
        forbidden = ["DROP", "DELETE", "UPDATE", "INSERT", "ALTER", "TRUNCATE"]

        for token in statement.tokens:
            if token.ttype is Keyword and token.value.upper() in forbidden:
                return False, f"Forbidden keyword detected: {token.value}"

        return True, None

    # ==================================================
    # Dynamic Table Validation
    # ==================================================

    def _validate_tables(self, query: str):

        parsed = sqlparse.parse(query)[0]
        allowed_tables = self._get_allowed_tables()

        for token in parsed.tokens:
            if isinstance(token, Identifier):
                table_name = token.get_real_name()
                if table_name and table_name not in allowed_tables:
                    return False, f"Unauthorized table: {table_name}"

        return True, None

    # ==================================================
    # Dynamic Column Validation
    # ==================================================

    def _validate_columns(self, query: str):

        parsed = sqlparse.parse(query)[0]
        table_columns = self._get_allowed_columns()

        for token in parsed.tokens:
            if isinstance(token, Identifier):
                column_name = token.get_real_name()

                if column_name:
                    if not any(
                        column_name in cols
                        for cols in table_columns.values()
                    ):
                        # Skip table names
                        if column_name not in table_columns:
                            return False, f"Unauthorized column: {column_name}"

        return True, None

    # ==================================================
    # Enforce LIMIT
    # ==================================================

    @staticmethod
    def _enforce_limit(query: str):

        if "limit" not in query.lower():
            query += " LIMIT 100"

        return query

    # ==================================================
    # Execute With Retry
    # ==================================================

    def _execute_with_retry(self, query: str):

        try:
            return self.db.run(query)

        except Exception as e:

            retry_prompt = f"""
            The following SQL failed:

            {query}

            Error:
            {str(e)}

            Fix the SQL.
            Only return a valid SELECT statement.
            """

            corrected_query = self.llm.invoke(
                retry_prompt
            ).content.strip()

            # Re-validate corrected query
            valid, msg = self._parse_and_validate_sql(corrected_query)
            if not valid:
                raise ValueError(msg)

            valid, msg = self._validate_tables(corrected_query)
            if not valid:
                raise ValueError(msg)

            valid, msg = self._validate_columns(corrected_query)
            if not valid:
                raise ValueError(msg)

            corrected_query = self._enforce_limit(corrected_query)

            return self.db.run(corrected_query)

    # ==================================================
    # Public Run Method
    # ==================================================

    def run(self, question: str) -> Dict[str, Any]:

        with langfuse.trace(name="SQL Agent") as trace:
            trace.update(input={"question": question})

            schema = self._extract_schema()

            formatted_prompt = self.prompt_template.format(
                schema=schema,
                question=question
            )

            generated_query = self.llm.invoke(formatted_prompt).content.strip()

            trace.update(metadata={"generated_query": generated_query})

            valid, msg = self._parse_and_validate_sql(generated_query)
            if not valid:
                trace.update(output={"error": msg})
                return {"source": self.constants.SQL_KEY, "error": msg}

            generated_query = self._enforce_limit(generated_query)

            result = self._execute_with_retry(generated_query)

            trace.update(output={"result": result})

            return {
                "source": self.constants.SQL_KEY,
                "query": generated_query,
                "result": result
            }
