# Blog Outline Generator with LangGraph

A LangGraph-based project that generates a blog outline from a topic and target audience.

The graph builds a short or long blog outline by:
- understanding the best blog form for the topic,
- generating supporting planning artifacts in parallel,
- selecting the appropriate outline generator,
- returning the final outline and execution messages.

```text
[Blog Topic]
      |
      v
understand_Blog_Type
      |
      +--> suggest_blog_angles ----+
      +--> build_section_outline --+--> route_after_understanding_blog_outline_type
      +--> suggest_seo_keywords -----+          |
                                         conditional
                                      /              \
                              short_blog_outline     long_form_blog_outline
                                      |              |
                                     END            END
```


---

## What This Project Does

The user provides:
- `blog topic`
- `target audience`

The graph then:

1. Understands the blog type.
2. Runs three specialist suggestion nodes in parallel:
   - suggest_blog_angles
   - build_section_outline
   - suggest_seo_keywords
3. Uses a decision node to choose whether the:
   - outlines should be long, or
   - outlines should be short
4. Routes to the correct final node.
5. Prints the blog outlines and message log.

---

## LangGraph Concepts Covered

| Concept | Where It Appears |
|---|---|
| State | `WellnessState` Pydantic model |
| Nodes | `build_section_outline`, `suggest_seo_keywords`, `suggested_blog_angles`, `long_form_blog_outline`, `short_blog_outline`, `understand_blog_outline_type` |
| Parallel execution | Three suggestion nodes run after `start` |
| Fan-in | All three specialist suggestions flow into `understand_blog_outline_type` |
| Conditional edges | `route_after_understanding_blog_outline_type` sends the graph to short or long outlines |
| Final output | `long_form_blog_outline` or `short_blog_outline` |
| Message accumulation | `messages: Annotated[list, operator.add]` |

---

## Project Files

```text
blog_outline_graph.py   Main LangGraph project file
requirements.txt        Python dependencies
.env.example            Example environment file
.gitignore              Ignored local files
README.md               Project documentation
```

---

## Setup

### 1. Create and activate a virtual environment

```powershell
python -m venv venv
venv\Scripts\activate
```

On macOS/Linux:

```bash
python -m venv venv
source venv/bin/activate
```

### 2. Install dependencies

```powershell
pip install -r requirements.txt
```

### 3. Configure your OpenAI API key

```powershell
copy .env.example .env
```

Edit `.env` and add your API key:

```text
OPENAI_API_KEY=sk-...
```

> Do not commit your actual `.env` file.

### 4. Run the project

```powershell
python blog_outline_graph.py
```

---

## Usage

When running the script, paste the blog topic and audience when prompted.

Example prompts:
- `How to launch a remote-first startup team`
- `Busy freelance developers looking for productivity systems`

The script will print:
- the final blog outline,
- the message log produced by each graph node.

---

## Graph Flow

1. `understand_blog_outline_type` decides whether the topic is short-form or long-form.
2. `suggest_blog_angles` produces 3-5 content angles.
3. `build_section_outline` creates the key blog sections and subpoints.
4. `suggest_seo_keywords` generates relevant SEO keyword ideas.
5. Depending on the blog form type, either `generate_short_blog_outline` or `generate_long_form_blog_outline` runs.
6. The final outline is returned and printed.

---

## Key Concepts

| Concept | Purpose |
|---|---|
| State model | `blogOutline` stores the task state across nodes |
| Nodes | Functions that update the state and return new fields |
| Parallel edges | `suggest_blog_angles`, `build_section_outline`, `suggest_seo_keywords` run before the decision node |
| Conditional routing | `route_after_understanding_blog_outline_type` chooses the outline generator |
| Message log | `messages: Annotated[list, operator.add]` accumulates node outputs |

---

## Recommended Improvements

- Add a prompt retry mechanism for more robust `ChatOpenAI` results.
- Validate user input before invoking the graph.
- Add a separate node for generating metadata or blog title ideas.
- Output the outline to a markdown file for reuse.

---

## Notes

- This is a demo project for LangGraph orchestration.
- The generated outline should be treated as a planning draft, not final published content.
- Adjust the `ChatOpenAI` model or prompt templates to match your desired tone and specificity.
