# Visual Pattern Reference

Quick visual reference for all implemented patterns.

## Pattern Overview

```
┌────────────────────────────────────────────────────────────────┐
│                    PATTERN SELECTION GUIDE                      │
├────────────────────────────────────────────────────────────────┤
│                                                                 │
│  Need tools?              → ReAct Pattern                       │
│  Complex multi-step?      → Plan & Execute Pattern             │
│  Need high quality?       → Reflection Pattern                 │
│  Document Q&A?            → RAG Pattern                         │
│  Multiple domains?        → Router Pattern                      │
│  Team coordination?       → Supervisor Pattern                  │
│  Need best accuracy?      → Combined Patterns                   │
│                                                                 │
└────────────────────────────────────────────────────────────────┘
```

## 1. ReAct Pattern

**Prompt + Agent + Tool Orchestration Graph**

```
User Query
    │
    ▼
┌─────────────────┐
│  Reasoning Node │  ◄──────┐
│  "Think about   │         │
│   what to do"   │         │
└────────┬────────┘         │
         │                  │
         ▼                  │
    Need tool?              │
         │                  │
    ┌────┴────┐             │
    │   YES   │   NO        │
    │         │   │         │
    ▼         │   ▼         │
┌─────────┐  │ ┌──────┐    │
│  Tool   │  │ │ END  │    │
│Execution│  │ └──────┘    │
└────┬────┘  │             │
     │       │             │
     └───────┴─────────────┘
```

**Flow**:
1. Agent reasons about the task
2. Decides if a tool is needed
3. Executes tool if needed
4. Loops back with tool results
5. Repeats until answer is complete

**Example**:
```
Query: "What's 25 * 47?"
Thought: "I need to calculate this"
Action: Use calculator(25 * 47)
Observation: Result is 1175
Answer: "25 * 47 = 1175"
```

---

## 2. Plan & Execute Pattern

**Planning Prompt + Execution Agent + Sequential Graph**

```
User Goal
    │
    ▼
┌─────────────────┐
│  Planner Node   │
│  "Break into    │
│   steps"        │
└────────┬────────┘
         │
         ▼
    [Step 1, Step 2, Step 3]
         │
         ▼
┌─────────────────┐
│ Execute Step 1  │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Execute Step 2  │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Execute Step 3  │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Replan Node    │  ──┐
│  "Check if      │    │
│   complete"     │    │
└────────┬────────┘    │
         │             │
    Complete?          │
         │             │
    ┌────┴────┐        │
    │   YES   │   NO   │
    │         │   │    │
    ▼         │   └────┘
  ┌──────┐   │
  │ END  │   │
  └──────┘   │
             ▼
      [Adjust plan]
```

**Flow**:
1. Planner creates step-by-step plan
2. Executor runs each step sequentially
3. Results accumulate
4. Replanner checks completion
5. Adjusts plan if needed

**Example**:
```
Goal: "Plan a trip to Paris"
Plan:
  1. Research hotels
  2. Find flights
  3. List top attractions
Execute:
  1. ✓ Hotels: Ritz, Bristol...
  2. ✓ Flights: $600-800...
  3. ✓ Attractions: Eiffel Tower...
Replan: Complete!
```

---

## 3. Reflection Pattern

**Generation + Critique + Revision Loop**

```
Task Input
    │
    ▼
┌─────────────────┐
│ Generator Node  │
│ "Create initial │
│  output"        │
└────────┬────────┘
         │
         ▼
   [Draft Output]
         │
         ▼
┌─────────────────┐
│  Critic Node    │
│ "Evaluate       │
│  quality"       │
└────────┬────────┘
         │
         ▼
  Score & Feedback
         │
    ┌────┴────┐
    │  Good?  │
    │         │
    ▼         ▼
  ┌──────┐  ┌─────────────┐
  │ END  │  │ Revise Node │
  └──────┘  │ "Improve    │
            │  based on   │
            │  feedback"  │
            └──────┬──────┘
                   │
                   └─────┐
                         │
                         ▼
                    [Loop back to Critic]
```

**Flow**:
1. Generator creates initial output
2. Critic evaluates quality
3. If score is low, Reviser improves it
4. Loops until quality threshold met
5. Returns final polished output

**Example**:
```
Task: "Explain neural networks"
Draft: "Neural networks are like brains..."
Critic: Score 6/10 - Too vague
Revise: "Neural networks are computational models..."
Critic: Score 9/10 - APPROVED
Output: Final revised version
```

---

## 4. RAG Pattern

**Retrieval + Context + Generation**

```
User Question
    │
    ▼
┌─────────────────┐
│ Retrieval Node  │
│ "Search vector  │
│  database"      │
└────────┬────────┘
         │
         ▼
┌─────────────────────┐
│    Vector Store     │
│ [Doc1, Doc2, Doc3]  │
└──────────┬──────────┘
           │
           ▼
    Top K Documents
           │
           ▼
┌─────────────────────┐
│ Evaluation Node     │
│ "Is this enough?"   │
└──────────┬──────────┘
           │
      ┌────┴────┐
      │ Enough? │
      │         │
      ▼         ▼
    ┌───┐   ┌──────────┐
    │NO │   │   YES    │
    └─┬─┘   └────┬─────┘
      │          │
      │          ▼
      │    ┌─────────────────┐
      │    │ Generation Node │
      │    │ "Answer with    │
      │    │  context"       │
      │    └────────┬────────┘
      │             │
      │             ▼
      │        Final Answer
      │        with Citations
      │
      └──► [Retrieve more]
```

**Flow**:
1. Query converted to embedding
2. Vector search finds similar docs
3. Evaluator checks if sufficient
4. Generator creates answer using context
5. Citations included from sources

**Example**:
```
Question: "What is LangGraph?"
Retrieve: [langgraph_intro.txt, ...]
Evaluate: Sufficient ✓
Generate: "LangGraph is a library for
          building stateful multi-actor
          applications... [Source: langgraph_intro.txt]"
```

---

## 5. Router Pattern

**Classification + Conditional Routing**

```
User Input
    │
    ▼
┌─────────────────┐
│  Router Node    │
│ "Classify       │
│  intent"        │
└────────┬────────┘
         │
         ▼
   Classification
         │
    ┌────┼────┬────┬────┐
    │    │    │    │    │
    ▼    ▼    ▼    ▼    ▼
┌────┐┌────┐┌────┐┌────┐┌────┐
│Tech││Gen ││Crea││Math││Chat│
│    ││    ││    ││    ││    │
└─┬──┘└─┬──┘└─┬──┘└─┬──┘└─┬──┘
  │     │     │     │     │
  └─────┴─────┴─────┴─────┘
              │
              ▼
        Specialized Response
```

**Flow**:
1. Router classifies the input
2. Routes to appropriate handler
3. Handler processes with domain expertise
4. Returns specialized response

**Example**:
```
Input: "How do I fix this React error?"
Router: TECHNICAL → Frontend Handler
Response: "This React error is caused by...
          Here's how to fix it: ..."
```

---

## 6. Supervisor Pattern

**Central Coordinator + Specialized Workers**

```
Task
  │
  ▼
┌──────────────────┐
│   Supervisor     │  ◄────────┐
│  "Delegate work" │           │
└────────┬─────────┘           │
         │                     │
    ┌────┼────┬────┐           │
    │    │    │    │           │
    ▼    ▼    ▼    ▼           │
┌──────┐┌──────┐┌──────┐┌──────┐
│Resear││Analy ││Write ││Review│
│cher  ││st    ││r     ││er    │
└───┬──┘└───┬──┘└───┬──┘└───┬──┘
    │       │       │       │
    └───────┴───────┴───────┘
                │
                └────────────────┘
```

**Flow**:
1. Supervisor analyzes task
2. Delegates to appropriate agent
3. Agent completes work
4. Returns to supervisor
5. Supervisor decides next step or completion

**Example**:
```
Task: "Write article about GraphQL"
Supervisor: Delegate to Researcher
Researcher: [Research GraphQL benefits]
Supervisor: Delegate to Writer
Writer: [Write article draft]
Supervisor: Delegate to Reviewer
Reviewer: [Review and suggest edits]
Supervisor: COMPLETE
```

---

## 7. Combined Pattern (ReAct + Reflection)

**Tool Use + Self-Correction**

```
Question
    │
    ▼
┌─────────────┐
│  Reasoning  │ ◄──────────┐
└──────┬──────┘            │
       │                   │
  Need tool?               │
       │                   │
   ┌───┴───┐               │
   │  YES  │  NO           │
   │       │  │            │
   ▼       │  │            │
┌─────┐    │  │            │
│Tool │    │  │            │
└──┬──┘    │  │            │
   │       │  │            │
   └───────┘  │            │
       │      │            │
       └──────┘            │
              │            │
              ▼            │
         [Answer]          │
              │            │
              ▼            │
       ┌──────────┐        │
       │  Critic  │        │
       └─────┬────┘        │
             │             │
        ┌────┴────┐        │
        │  Good?  │        │
        │         │        │
        ▼         ▼        │
      ┌───┐   ┌────────┐  │
      │END│   │ Revise │  │
      └───┘   └────┬───┘  │
                   │      │
                   └──────┘
```

**Flow**:
1. ReAct loop: Reason → Tool → Reason
2. Generate answer
3. Critic evaluates
4. Revise if needed (may use tools)
5. Loop until approved

**Example**:
```
Q: "What's the latest Python version and its key features?"
Reasoning: Need to search
Tool: search("latest Python version")
Result: "Python 3.12, Oct 2023"
Answer: "Python 3.12 released October 2023..."
Critic: Missing key features - Score 6/10
Revise: Search for features
Tool: search("Python 3.12 features")
Answer: "Python 3.12 includes PEP 701..."
Critic: Complete and accurate - APPROVED
```

---

## Pattern Comparison Matrix

```
┌──────────────┬──────┬────────┬────────┬──────┬────────┬───────────┬──────────┐
│   Feature    │ReAct │ Plan & │Reflect │ RAG  │ Router │Supervisor │ Combined │
│              │      │Execute │        │      │        │           │          │
├──────────────┼──────┼────────┼────────┼──────┼────────┼───────────┼──────────┤
│ Tool Use     │  ✓✓  │   ✓    │   -    │  -   │   -    │     ✓     │   ✓✓     │
│ Planning     │  -   │   ✓✓   │   -    │  -   │   -    │     ✓     │    -     │
│ Quality      │  ✓   │   ✓    │   ✓✓   │  ✓✓  │   ✓    │     ✓     │   ✓✓     │
│ Retrieval    │  -   │   -    │   -    │  ✓✓  │   -    │     -     │    -     │
│ Multi-Domain │  -   │   -    │   -    │  -   │   ✓✓   │     ✓     │    -     │
│ Coordination │  -   │   -    │   -    │  -   │   -    │     ✓✓    │    -     │
│ Complexity   │  ⭐   │  ⭐⭐  │  ⭐⭐  │ ⭐⭐ │  ⭐⭐  │   ⭐⭐⭐   │  ⭐⭐⭐   │
│ Cost         │  $   │  $$    │  $$    │  $$  │   $    │    $$$    │   $$$    │
│ Latency      │  ⚡   │  ⚡⚡  │  ⚡⚡  │  ⚡  │   ⚡   │   ⚡⚡    │   ⚡⚡   │
└──────────────┴──────┴────────┴────────┴──────┴────────┴───────────┴──────────┘

Legend:
  ✓✓ = Excellent    ⭐ = Simple       ⚡ = Fast
  ✓  = Good         ⭐⭐ = Moderate    ⚡⚡ = Slower
  -  = Not focus    ⭐⭐⭐ = Complex     $ = Cost level
```

---

## When to Use Each Pattern

### ReAct - Use When:
- ✅ Task requires external tools (search, APIs, calculators)
- ✅ Step-by-step reasoning is beneficial
- ✅ Simple workflows (3-5 steps)
- ❌ Avoid for: Pure text generation, long-term planning

### Plan & Execute - Use When:
- ✅ Complex multi-step objectives (>5 steps)
- ✅ Steps have dependencies
- ✅ Planning upfront helps (travel, workflows)
- ❌ Avoid for: Simple tasks, real-time interactions

### Reflection - Use When:
- ✅ Quality is critical
- ✅ Iterative improvement beneficial
- ✅ Self-correction needed
- ❌ Avoid for: Time-sensitive tasks, cost-sensitive applications

### RAG - Use When:
- ✅ Answers need grounding in documents
- ✅ Large knowledge base exists
- ✅ Factual accuracy critical
- ❌ Avoid for: Creative tasks, when docs don't exist

### Router - Use When:
- ✅ Multiple distinct domains
- ✅ Different handling strategies needed
- ✅ Intent classification beneficial
- ❌ Avoid for: Single-domain apps, simple routing

### Supervisor - Use When:
- ✅ Complex tasks need specialization
- ✅ Team coordination beneficial
- ✅ Hierarchical structure makes sense
- ❌ Avoid for: Simple tasks, single-agent sufficient

### Combined - Use When:
- ✅ Highest accuracy needed
- ✅ Both tools and validation required
- ✅ Budget allows for complexity
- ❌ Avoid for: Simple tasks, latency-sensitive apps

---

## Pattern Evolution Path

Start simple and evolve as needed:

```
Level 1: Simple ReAct
   │
   ├──► Add Reflection → Better Quality
   │
   ├──► Add Router → Multi-Domain
   │
   └──► Add Planning → Complex Tasks
          │
          ├──► Add RAG → Grounded Responses
          │
          └──► Add Supervisor → Team Coordination
                 │
                 └──► Full System Integration
```

**Recommendation**: Start with the simplest pattern that solves your problem, then compose as complexity demands.

---

## Quick Reference

**Need to...**
- Use tools? → **ReAct**
- Break down complex goal? → **Plan & Execute**
- Ensure quality? → **Reflection**
- Answer from documents? → **RAG**
- Handle multiple domains? → **Router**
- Coordinate specialists? → **Supervisor**
- Maximum accuracy? → **Combined**

**Remember**: The best pattern is the simplest one that solves your problem!
