# =============================================================================
# Blog Outlines Generator -- A LangGraph Project
# =============================================================================
#
# This project teaches you how LangGraph works by building a blog outlines
# generator that creates structured content for various topics and audiences.
#
# WHAT THIS DOES:
# A user enters a blog topic and target audience. The system runs 3 suggestion engines in
# PARALLEL (content angles, SEO keywords, section outlines), then a decision node picks the
# best approach and routes to either a SHORT_FORM (500-1000 words) or a
# LONG_FORM (1500-3000 words) outline based on complexity.
#
# LANGGRAPH CONCEPTS COVERED:
# 1. State Management (Pydantic) -- Blog Topic, Audience
# 2. Nodes -- each function does one job (suggest blog angles, SEO keywords, section outlines)
# 3. Parallel Execution -- 3 blog outline generation nodes run at the same time
# 4. Fan-in -- waiting for all 3 nodes before picking the best
# 5. Conditional Edges -- routing to short vs long based on complexity
# 6. Graph Compilation -- turning the graph definition into a runnable app
#
# GRAPH STRUCTURE:
#
#   START
#     |
#   understand_blog_outline_type
#     |
#     +---> suggest_blog_angles --------+
#     |                               |
#     +---> build_section_outline ------+---> route_after_understanding_blog_outline_type
#     |                               |         |
#     +---> suggest_seo_keywords -----+    (conditional)
#                                        /          \
#                                   short?         long?
#                                     |               |
#                               short_blog_outline   long_form_blog_outline
#                                     |               |
#                                    END             END
#
# HOW TO RUN:
#   python blog_outline_graph.py
#
# DEPENDENCIES (same as requirements.txt):
#   langgraph, langchain-openai, python-dotenv, pydantic
#
# =============================================================================

import sys
import operator
import json
from typing import Annotated

from dotenv import load_dotenv
from pydantic import BaseModel
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, START, END

sys.stdout.reconfigure(encoding="utf-8")
load_dotenv()

class blogOutline(BaseModel):
    topic: str = ""
    audience: str = ""
    blog_form_type: str = ""
    suggested_blog_angles: str = ""
    build_section_outline: str = ""
    suggest_seo_keywords: str = ""
    short_blog_outline: str = ""
    long_form_blog_outline: str = ""
    final_blog_outline: str = ""
    messages: Annotated[list, operator.add] = []

llm = ChatOpenAI(
    model="gpt-4.1-mini",
    temperature=0.7)

def understand_blog_outline_type(state: blogOutline) -> dict:
    prompt = f"""
    You are a professional content strategist and copywriter. 
    Your task is to understand the blog topic and audience, and 
    Determine whether the topic is best suited for:

    - SHORT_FORM (500-1000 words)
    - LONG_FORM (1500-3000 words)

    Consider:
    - Topic complexity
    - Breadth of information required
    - Audience expertise
    - Search intent
    
    Blog Topic: {state.topic}
    Audience: {state.audience}
    Blog Form Type: {state.blog_form_type}
    
    Return only:
    SHORT_FORM
    or
    LONG_FORM
    """
    
    response = llm.invoke(prompt)
    response_content = response.content.strip()
    
    print(f"[understand_blog_outline_type] raw response: {response_content}")
    
    return {
        "blog_form_type": response_content,
        "messages": [f"[blog_form_type] identified: {response_content}"]
    }

def suggest_blog_angles(state: blogOutline) -> dict:
    prompt = f"""
    You are a professional content strategist and copywriter. 
    Your task is to suggest 3-5 unique blog angles for the given topic and audience.

    Blog Topic: {state.topic}
    Audience: {state.audience}
    
    Return only:
    - A numbered list of suggested blog angles.
    """
    
    response = llm.invoke(prompt)
    response_content = response.content.strip()
    
    return {
        "suggested_blog_angles": response_content,
        "messages": [f"[suggested_blog_angles] generated"]
    }

def build_section_outline(state: blogOutline) -> dict:
    prompt = f"""
    You are a professional content strategist and copywriter. 
    Your task is to create a well-structured blog outline based on the provided blog topic, 
    target audience.

    input:
        Blog Topic: {state.topic}
        Audience: {state.audience}
            
    Instructions:

    -Draft the main sections (H2 headings) of the blog.
    -For each main section, provide relevant sub-points (H3s or bullet points) that should be covered.
    -Ensure the outline flows logically from introduction to conclusion.
    -Tailor the depth and complexity of the outline to the target audience.
    -Focus on providing educational, engaging, and actionable content.
    -Avoid writing the full blog content; only create the outline structure.

    Return only:
    - A structured section outline with headings and subheadings.
    """
    
    response = llm.invoke(prompt)
    response_content = response.content.strip()
    
    return {
        "build_section_outline": response_content,
        "messages": [f"[build_section_outline] generated"]
    }

def suggest_seo_keywords(state: blogOutline) -> dict:
    prompt = f"""
    You are a professional SEO strategist and content marketer. 
    Your task is to suggest 5-10 relevant SEO keywords for the given blog topic, audience.

    input:
        Blog Topic: {state.topic}
        Audience: {state.audience}
        
    Instructions:

    - Suggest keywords that are relevant to the blog topic and audience.
    - Consider search volume, competition, and relevance.
    - Include a mix of short-tail and long-tail keywords.
    - Avoid generic or overly broad keywords.
    
    Return only:
    - A numbered list of suggested SEO keywords.
    """
    
    response = llm.invoke(prompt)
    response_content = response.content.strip()
    
    return {
        "suggest_seo_keywords": response_content,
        "messages": [f"[suggest_seo_keywords] generated"]
    }

def generate_short_blog_outline(state: blogOutline) -> dict:
    prompt = f"""
    You are a professional content strategist and copywriter. 
    Your task is to generate a concise short-form blog outline based on the provided blog topic, 
    target audience, suggested blog angles, section outline, and SEO keywords.

    input:
        Blog Topic: {state.topic}
        Audience: {state.audience}
        Suggested Blog Angles: {state.suggested_blog_angles}
        Blog Form Type: {state.blog_form_type}
        Section Outline: {state.build_section_outline}
        SEO Keywords: {state.suggest_seo_keywords}
    
    Instructions:

    - Create a short-form blog outline (500-1000 words).
    - Ensure the outline is structured with headings and subheadings.
    - Incorporate the suggested SEO keywords naturally into the outline.
    - Focus on providing educational, engaging, and actionable content.
    - Avoid writing the full blog content; only create the outline structure.

    Return only:
    - A structured short-form blog outline with headings and subheadings.
    """
    
    response = llm.invoke(prompt)
    response_content = response.content.strip()
    
    return {
        "short_blog_outline": response_content,
        "final_blog_outline": response_content,
        "messages": [f"[short_blog_outline] generated"]
    }

def generate_long_form_blog_outline(state: blogOutline) -> dict:

    prompt = f"""
    You are a professional content strategist and copywriter. 
    Your task is to generate a comprehensive long-form blog outline based on the provided blog topic, 
    target audience, suggested blog angles, section outline, and SEO keywords.

    input:
        Blog Topic: {state.topic}
        Audience: {state.audience}
        Suggested Blog Angles: {state.suggested_blog_angles}
        Blog Form Type: {state.blog_form_type}
        Section Outline: {state.build_section_outline}
        SEO Keywords: {state.suggest_seo_keywords}
    
    Instructions:

    - Create a long-form blog outline (1500-3000 words).
    - Ensure the outline is structured with headings and subheadings.
    - Incorporate the suggested SEO keywords naturally into the outline.
    - Focus on providing educational, engaging, and actionable content.
    - Avoid writing the full blog content; only create the outline structure.

    Return only:
    - A structured long-form blog outline with headings and subheadings.
    """
    
    response = llm.invoke(prompt)
    response_content = response.content.strip()
    
    return {
        "long_form_blog_outline": response_content,
        "final_blog_outline": response_content,
        "messages": [f"[long_form_blog_outline] generated"]
    }

def route_after_understanding_blog_outline_type(state: blogOutline) -> str:
    normalized_type = (state.blog_form_type or "").upper()
    if "LONG" in normalized_type:
        print("[router] Routing to generate_long_form_blog_outline")
        return "LONG"
    else:
        print("[router] Routing to generate_short_blog_outline")
        return "SHORT"

graph = StateGraph(blogOutline)

graph.add_node("understand_blog_outline_type", understand_blog_outline_type)
graph.add_node("suggest_blog_angles", suggest_blog_angles)
graph.add_node("build_section_outline", build_section_outline)
graph.add_node("suggest_seo_keywords", suggest_seo_keywords)
graph.add_node("generate_short_blog_outline", generate_short_blog_outline)
graph.add_node("generate_long_form_blog_outline", generate_long_form_blog_outline)


graph.add_edge(START, "suggest_blog_angles")
graph.add_edge(START, "build_section_outline")
graph.add_edge(START, "suggest_seo_keywords")

graph.add_edge("suggest_blog_angles", "understand_blog_outline_type")
graph.add_edge("build_section_outline", "understand_blog_outline_type")
graph.add_edge("suggest_seo_keywords", "understand_blog_outline_type")

graph.add_conditional_edges(
    "understand_blog_outline_type",
    route_after_understanding_blog_outline_type,
    {
        "LONG": "generate_long_form_blog_outline",
        "SHORT": "generate_short_blog_outline"
    }
)

graph.add_edge("generate_short_blog_outline", END)
graph.add_edge("generate_long_form_blog_outline", END)

app = graph.compile()

def run_generate_blog_outline(topic: str, audience: str) -> dict:
    """Generate a blog outline based on the provided topic and audience.
    
    args:
        topic: The topic of the blog.
        audience: The target audience for the blog.

    returns:
        A dictionary containing the generated blog outline and related information.
    """
    print("=" * 60)
    print("BLOG OUTLINE GENERATOR...")
    print("=" * 60)
    print(f"Topic: {topic}")
    print(f"Audience: {audience}")
    print("=" * 60)
    
    result = app.invoke({
        "topic": topic, 
        "audience": audience, 
        "messages": []
    })

    print("\n" + "=" * 60)
    print("Your blog outline has been generated successfully!")
    print("=" * 60)
    final_outline = result.get("final_blog_outline") or result.get("long_form_blog_outline") or result.get("short_blog_outline")
    print(f"Final Blog Outline:\n{final_outline}")

    print("\n" + "-" * 60)
    print(" Messages Log:")
    print("-" * 60)
    for message in result.get("messages", []):
        print(message)
    print("\n")
    return result

if __name__ == "__main__":
    print("\n" + "=" * 50)
    print("Welcome to the Blog Outline Generator!")
    print("This tool generates a blog outline based on the provided topic and audience.")
    print("=" * 50 + "\n")
    print("Paste the blog topic and target audience.")
    print("Type 'quit' or 'q' or 'exit' at any prompt to stop.\n")

    while True:
        topic = input("Paste the blog topic: ").strip()
        if topic.lower() in ["quit", "q", "exit"]:
            print("Goodbye!")
            break

        audience = input("Paste the target audience: ").strip()
        if audience.lower() in ["quit", "q", "exit"]:
            print("Goodbye!")
            break

        try:
            run_generate_blog_outline(topic, audience)
        except Exception as e:
            print(f"An error occurred: {e}")





