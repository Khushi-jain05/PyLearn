# Where I Used AI

I used Claude Code as an AI coding assistant throughout the development of this project. I also used an AI tool to draft additional test cases. However, the project planning, product decisions, problem definition, user flow, and overall direction were my own. The table below explains my contributions and where AI assisted.

| Part | Me | AI |
|---|---|---|
| Understanding the brief | Read and understood the brief, identified the requirements, and defined the project goals. | Helped clarify technical concepts and requirements when needed. |
| Topic and approach | Independently chose Python loops as the focus, defined the Easy / Medium / Hard levels, and decided how the misconception finder should work. | Assisted with technical discussions and implementation suggestions. |
| Misconception list | Created the initial 12 misconceptions with examples, reviewed additional suggestions, and made the final decision on which misconceptions to include. | Suggested 10 additional misconceptions (E5–E7, M5–M8, H5–H7), which I reviewed and selectively incorporated. |
| Product planning and user flow | Independently planned the entire product, including the PyLearn concept, practice-page structure, beginner learning experience, step-by-step explanations, AI chat tutor, and overall user journey. Made all product and design decisions. | Assisted in translating my requirements and decisions into designs and implementation. |
| Code (agent, interpreter, web app, lessons, Groq tutor) | Reviewed the implementation, tested features, identified issues, and guided corrections based on the intended behaviour. | Used Claude Code to write and implement the code across the application. |
| Testing workflow (evaluate.py, add_case.py, checks) | Defined the testing requirements, used the workflow to create and validate cases, and reviewed the results. | Helped write the testing scripts and automate checks. |
| Test cases and labels | Independently wrote 6 cases (U01–U06). Reviewed the drafted cases, made the final decision on every label before evaluation, and relabelled 9 cases as `unsure` where the evidence was insufficient. | Drafted 36 additional cases (T01–T36) using an AI-generated prompt and assisted with checking their outputs and identifying potentially weak labels. |
| Results and failure analysis | Reviewed the evaluation results, assessed incorrect predictions, and made decisions about the quality of the system. | Helped run the evaluation and prepare initial explanations of failures. |
| Running app | Tested the application and provided feedback that drove improvements, including fixing unhelpful "I'm not sure" responses, unclear explanations, navbar behaviour, and chat scrolling. | Implemented the fixes based on my feedback. |

**Important clarification:** The optional AI tutor uses a Groq LLM only to explain concepts and facts already verified by the interpreter. It does not determine the misconception diagnosis or evaluation score. Those decisions are handled by the project's own logic.