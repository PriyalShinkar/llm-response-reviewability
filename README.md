\# LLM Response Reviewability: A Preliminary Case Study of Open WebUI



A small exploratory experiment investigating whether the system-prompt configuration behind an earlier LLM response can be identified after the configuration changes.



\## Research Question



Can the system-prompt configuration used for a historical LLM response be identified from application records after the configuration changes?



\## Background



Cobbe, Lee and Singh's work on \[reviewable automated decision-making](https://arxiv.org/abs/2102.04201) discusses how record-keeping can support accountability in algorithmic systems.



This experiment examines one narrow aspect of reviewability: linking a stored LLM response to the system prompt used when it was generated.



The application under investigation is \[Open WebUI](https://github.com/open-webui/open-webui), an existing open-source project.



\## Architecture



```text

User --> Open WebUI (Docker) --> FastAPI mock server

&#x20;             |                        |

&#x20;             v                        v

&#x20;      SQLite database           Request log

&#x20;             |

&#x20;             v

&#x20;     Read-only Python scripts

```



The mock server implements OpenAI-compatible endpoints, records outgoing requests and returns fixed-template responses with unique identifiers. No actual LLM was run or trained, and no paid API was used.



\## Environment



| Component | Version |

|---|---|

| Operating system | Windows |

| Python | 3.12.10 |

| FastAPI | 0.170.1 |

| Uvicorn | 0.58.0 |

| Database | SQLite |

| Container runtime | Docker Desktop |

| Application | Open WebUI official slim image |



Image digest:

`sha256:2fd7822caace87f6280511ac393ad943eef17abfdf6951b86b39f75c91fdf0c2`



\## Methodology



1\. Deployed Open WebUI locally in an isolated Docker container.

2\. Connected the application to a FastAPI mock endpoint.

3\. Configured the test model with Prompt A: `PILOT\_PROMPT\_A: Respond concisely and formally.`

4\. Asked "what is database" and verified the outgoing request.

5\. Downloaded the baseline database snapshot.

6\. Changed the configuration to Prompt B: `PILOT\_PROMPT\_B: Respond casually and in detail.`

7\. Asked the same question in a separate conversation and verified the outgoing request.

8\. Downloaded the updated database snapshot.

9\. Compared both snapshots using read-only Python scripts.

10\. Examined the response records for direct configuration-version references.



\## Observed Results



| Record | Before change | After change |

|---|---|---|

| Prompt A | `model.params`, `model\_history.snapshot` | `model\_history.snapshot` |

| Prompt B | Not found | `model.params`, `model\_history.snapshot` |

| First response | Present | Present |

| Second response | Not found | Present |



\### Configuration and Response Timeline



| Record | Timestamp |

|---|---:|

| Prompt A configuration | 1798537240 |

| First response | 1798537331 |

| Prompt B configuration | 1798537717 |

| Second response | 1798537729 |



Both responses recorded the same model identifier.



Neither examined `chat\_message` row contained either of the corresponding model configuration version IDs.



\## Interpretation



Open WebUI retained both configurations and both responses.



Timestamp comparison provided an indirect way to associate each response with a configuration in this controlled scenario. However, a direct version reference was not found in the response records examined.



This does not establish whether such references exist elsewhere in the application.



\## Repository Contents



\- `mock\_server.py` - Mock model endpoint and request recorder.

\- `compare\_records.py` - Database snapshot comparison.

\- `check\_version\_links.py` - Configuration reference examination.

\- `comparison.txt` - Recorded database comparison results.

\- `version\_links.txt` - Recorded version reference results.



\## Reproduction



Create a Python virtual environment and install the dependencies:



```powershell

python -m venv .venv

.\\.venv\\Scripts\\python.exe -m pip install fastapi==0.170.1 uvicorn==0.58.0

```



Start the mock server:



```powershell

.\\.venv\\Scripts\\python.exe -m uvicorn mock\_server:app --host 0.0.0.0 --port 8123

```



In a separate terminal, launch Open WebUI:



```powershell

docker run -d --name rc-reviewability-webui -p 127.0.0.1:3100:8080 --add-host=host.docker.internal:host-gateway -v rc-reviewability-data:/app/backend/data ghcr.io/open-webui/open-webui@sha256:2fd7822caace87f6280511ac393ad943eef17abfdf6951b86b39f75c91fdf0c2

```



Open `http://localhost:3100` and configure an OpenAI-compatible Chat Completions connection using:



\- URL: `http://host.docker.internal:8123/v1`

\- API key: a dummy local test value



Follow the methodology above and save the database snapshots as `baseline.db` and `after.db`.



Replace the hardcoded response identifiers in the analysis scripts with the identifiers generated during your own experiment.



Run:



```powershell

.\\.venv\\Scripts\\python.exe compare\_records.py

.\\.venv\\Scripts\\python.exe check\_version\_links.py

```



Raw databases and request logs are intentionally excluded from this repository.



\## Limitations



\- One application, one model configuration, two prompts and two responses, tested in a single run.

\- Application audit logs and other possible sources of version linkage were not examined.

\- The direct-reference check was limited to configuration version identifiers in the examined response rows.

\- Rollbacks, regeneration, deletion and concurrent configuration changes were not tested.

\- No conclusions about model behaviour, legal compliance or general AI accountability can be drawn.



\## Authorship and AI Assistance



The scripts and documentation were developed with AI assistance. I configured and executed the experiment locally and recorded its results.



This is an independent preliminary exercise, not a peer-reviewed study or research endorsed by Prof. Singh or the Open WebUI project.

