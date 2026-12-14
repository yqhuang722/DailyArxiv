
import sys
import time
import pytz
from datetime import datetime

from utils import get_daily_papers_by_keyword_with_retries, generate_table, back_up_files, \
    restore_files, remove_backups, get_daily_date


beijing_timezone = pytz.timezone('Asia/Shanghai')

# Get current Beijing date
current_date = datetime.now(beijing_timezone).strftime("%Y-%m-%d")

# Get last update date from README.md
with open("README.md", "r") as f:
    for line in f:
        if "Last update:" in line:
            last_update_date = line.split(": ")[1].strip()
            break

# Research keywords
keywords = [
    "Graph Foundation Model",
    "Graph Large Language Model",
    "Graph Language Model",
    "Graph Neural Networks and Large Language Models",
    "Graph Language Alignment",
    "Graph In-Context Learning",
    "Graph Prompt Learning",
    "Graph Instruction Tuning",
    "Text-Attributed Graph",
    "Graph Self-Improvement",
    "Graph Test-Time Adaptation"
]

# Exclude GraphRAG-related papers
exclude_keywords = [
    "graphrag",
    "graph rag",
    "graph-rag",
    "retrieval-augmented generation",
    "retrieval augmented generation",
    "graph-based rag",
    "graph-based retrieval"
]

max_result = 50
issues_result = 5

column_names = ["Title", "Link", "Abstract", "Date", "Comment"]

# Back up README.md and ISSUE_TEMPLATE.md
back_up_files()

# Write to README.md
f_rm = open("README.md", "w")

f_rm.write("# Daily Papers\n")
f_rm.write(
    "The project automatically fetches the latest papers from arXiv "
    "based on keywords.\n\n"
    "The subheadings in the README file represent the search keywords.\n\n"
    "Only the most recent articles for each keyword are retained, "
    "up to a maximum of {0} papers.\n\n"
    "You can click the 'Watch' button to receive email notifications.\n\n"
    "Last update: {1}\n\n".format(max_result, current_date)
)

# Write to ISSUE_TEMPLATE.md
f_is = open(".github/ISSUE_TEMPLATE.md", "w")

f_is.write("---\n")
f_is.write(
    "title: Latest {0} Papers per Keyword - {1}\n".format(
        issues_result, get_daily_date()
    )
)
f_is.write("labels: documentation\n")
f_is.write("---\n")
f_is.write(
    "**Please check the [Github]"
    "(https://github.com/yqhuang722/DailyArxiv) "
    "page for a better reading experience and more papers.**\n\n"
)

# Fetch papers for each keyword
for keyword in keywords:

    print("Searching for: {}".format(keyword))

    f_rm.write("## {0}\n".format(keyword))
    f_is.write("## {0}\n".format(keyword))

    if len(keyword.split()) == 1:
        link = "AND"
    else:
        link = "OR"

    papers = get_daily_papers_by_keyword_with_retries(
        keyword,
        column_names,
        max_result,
        link
    )

    # Restore files if fetching fails
    if papers is None:
        print("Failed to get papers!")
        f_rm.close()
        f_is.close()
        restore_files()
        sys.exit("Failed to get papers!")

    # Filter out GraphRAG-related papers by title
    original_count = len(papers)

    papers = [
        paper for paper in papers
        if not any(
            excluded in str(paper["Title"]).lower()
            for excluded in exclude_keywords
        )
    ]

    print(
        "Retained {} papers, excluded {} papers.".format(
            len(papers),
            original_count - len(papers)
        )
    )

    # Generate tables
    rm_table = generate_table(papers)

    is_table = generate_table(
        papers[:issues_result],
        ignore_keys=["Abstract"]
    )

    # Update README.md
    f_rm.write(rm_table)
    f_rm.write("\n\n")

    # Update ISSUE_TEMPLATE.md
    f_is.write(is_table)
    f_is.write("\n\n")

    # Avoid excessive requests to arXiv API
    time.sleep(5)

# Close files and remove backups
f_rm.close()
f_is.close()
remove_backups()

print("Daily arXiv update completed successfully!")
