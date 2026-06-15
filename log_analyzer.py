import os
import json
import csv
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

load_dotenv()

# 1. LLM - Groq
llm = ChatGroq(
    model="llama-3.1-8b-instant",
    api_key=os.getenv("GROQ_API_KEY"),
    temperature=0.1
)

# 2. Prompt template
prompt = ChatPromptTemplate.from_messages([
    ("system", """You are a senior Java/WebLogic production support engineer
specializing in insurance claims processing systems.
Analyze the provided log and respond ONLY with this exact JSON — no text before or after:
{{
  "error_type": "short error class name",
  "component": "which service or module failed",
  "probable_cause": "2-3 sentence explanation",
  "suggested_fix": "concrete actionable steps",
  "severity": "LOW | MEDIUM | HIGH | CRITICAL"
}}
Severity rules — follow strictly:
- CRITICAL: system down, data loss, security breach, entire batch job failed
- HIGH: database connectivity failure, external service down, multiple transactions failing
- MEDIUM: single transaction failing unexpectedly, unhandled exception, needs investigation
- LOW: expected business rule rejection (duplicates, missing fields, validation failures),
       no data loss, system working as designed
- For timeout errors always recommend retry with exponential backoff as primary fix"""),
    ("human", "Analyze this log:\n\n{log_text}")
])

# 3. Chain - modern LCEL pipe syntax
chain = prompt | llm | StrOutputParser()

# 4. Analyze function
def analyze_log(log_text):
    response = chain.invoke({"log_text": log_text})
    # Clean response in case model adds extra text
    response = response.strip()
    if response.startswith("```"):
        response = response.split("```")[1]
        if response.startswith("json"):
            response = response[4:]
    return json.loads(response.strip())

# 5. Print report
def print_report(name, result):
    icons = {"CRITICAL": "!!!", "HIGH": ">> ", "MEDIUM": "-- ", "LOW": "   "}
    icon = icons.get(result["severity"], "")
    print(f"\n{'='*55}")
    print(f"Log      : {name}")
    print(f"Severity : {icon}[{result['severity']}]")
    print(f"Error    : {result['error_type']}")
    print(f"Component: {result['component']}")
    print(f"Cause    : {result['probable_cause']}")
    print(f"Fix      : {result['suggested_fix']}")

# 6. Sample logs
log1 = """
2024-03-15 09:23:11 ERROR [ClaimProcessorService]
java.lang.NullPointerException: Cannot invoke method getClaimId() on null object
    at com.example.claims.ClaimProcessorService.processEntry(ClaimProcessorService.java:142)
    at com.example.claims.BatchJobRunner.execute(BatchJobRunner.java:87)
    at com.example.scheduler.JobScheduler.run(JobScheduler.java:45)
Caused by: java.lang.NullPointerException
    at com.example.claims.ClaimValidator.validate(ClaimValidator.java:67)
"""

log2 = """
2024-03-15 11:45:33 ERROR [DataSourceManager]
java.sql.SQLException: ORA-12541: TNS:no listener
    at oracle.jdbc.driver.T4CConnection.logon(T4CConnection.java:412)
    at com.example.db.ConnectionPool.getConnection(ConnectionPool.java:203)
    at com.example.claims.ClaimRepository.findById(ClaimRepository.java:88)
WARN  [DataSourceManager] Retrying connection attempt 3/3 - all attempts failed
"""

log3 = """
2024-03-15 14:12:05 ERROR [ClaimIngestionService]
com.example.exception.DuplicateClaimException: Claim ID CLM-20240315-4471 already exists
    at com.example.claims.ClaimIngestionService.ingest(ClaimIngestionService.java:99)
    at com.example.batch.SpreadsheetProcessor.processRow(SpreadsheetProcessor.java:54)
INFO  [ClaimIngestionService] Skipping duplicate entry - original created at 2024-03-14 09:00:00
"""

log4 = """
2024-03-15 16:30:22 ERROR [ThirdPartyIntegrationService]
java.net.SocketTimeoutException: Read timed out after 30000ms
    at com.example.integration.HttpClient.post(HttpClient.java:178)
    at com.example.integration.ThirdPartyIntegrationService.submitClaim(ThirdPartyIntegrationService.java:234)
WARN  [ThirdPartyIntegrationService] UAT endpoint unreachable - notifying integration team
"""

log5 = """
2024-03-15 17:05:44 ERROR [ClaimValidationService]
com.example.exception.InvalidClaimDataException: Missing mandatory field 'policyNumber' in row 23
    at com.example.validation.ClaimValidator.validateMandatoryFields(ClaimValidator.java:112)
    at com.example.batch.SpreadsheetProcessor.validateRow(SpreadsheetProcessor.java:78)
INFO  [ClaimValidationService] Row 23 rejected - claim not created
"""

logs = [log1, log2, log3, log4, log5]
log_names = ["NullPointer", "DB Connection", "Duplicate Claim", "Timeout", "Invalid Data"]

# 7. Run analysis
print("="*55)
print("PRODUCTION LOG RCA ANALYZER")
print("Powered by Groq (Llama 3.1) + LangChain")
print("="*55)

results_data = []
for name, log in zip(log_names, logs):
    result = analyze_log(log)
    result["log_name"] = name
    results_data.append(result)
    print_report(name, result)

# 8. Export CSV
with open("rca_report.csv", "w", newline="") as f:
    fieldnames = ["log_name", "error_type", "component",
                  "severity", "probable_cause", "suggested_fix"]
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(results_data)

print(f"\n{'='*55}")
print(f"✅ Analyzed {len(results_data)} logs")
print(f"✅ Report saved to rca_report.csv")
print(f"{'='*55}")