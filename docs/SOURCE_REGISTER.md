# Research & Source Register

Access checked on 2026-08-05 unless stated otherwise.

| Source | Authority / use | How it influenced the project |
|---|---|---|
| [UCI Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii) | Primary dataset card | Selected dataset, row count, period, schema, cancellation-prefix definition and CC BY 4.0 licence |
| [Online Retail II DOI](https://doi.org/10.24432/C5CG6D) | Persistent dataset record | Citation and attribution |
| [Microsoft Power BI star-schema guidance](https://learn.microsoft.com/en-us/power-bi/guidance/star-schema) | Primary vendor architecture guidance | Separate fact/dimension tables, consistent fact grain and filter-friendly dimensions |
| [SQLite window-function documentation](https://www.sqlite.org/windowfunctions.html) | Primary database documentation | Portable `LAG` and cumulative-share queries |
| [OMG BPMN 2.0.2](https://www.omg.org/spec/BPMN/) | Official modelling standard | Gateway/activity/start/end semantics for the process view |
| [IIBA Business Analysis Standard](https://www.iiba.org/globalassets/business-analysis-resources/the-business-analysis-standard/files/the-business-analysis-standard.pdf) | Professional BA standard | Decision-centric requirements, stakeholders, traceability and outcome framing |
| [Kaggle: E-Commerce Sales and Profit Analysis](https://www.kaggle.com/datasets/nalisha/e-commerce-sales-and-profit-analysis-dataset) | Alternative evaluated, not selected | Contains synthetic sales/profit fields but only 3,500 rows; rejected as primary source in favour of real, larger UCI data |

## Research conclusion

The original project concept included profitability. Source inspection showed that UCI Online Retail II provides quantity and price but no product cost/COGS. Adding a synthetic margin would create false precision. The implemented scope therefore uses real UCI data and changes the decision problem to **sales value, cancellations and customer value**.

The rejected Kaggle alternative can support a separate margin-modelling exercise, but it should not be blended with this project because its synthetic generation and schema describe a different evidence base.
