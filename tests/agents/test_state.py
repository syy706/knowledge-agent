from knowledge_agent.agents.state import AgentState


def test_agent_state_defaults():
    state = AgentState()
    assert state.messages == []
    assert state.intent is None
    assert state.plan_id is None
    assert state.memories == []


def test_agent_state_with_data():
    state = AgentState(
        messages=[{"role": "user", "content": "hi"}],
        intent="planner",
        plan_id=1,
    )
    assert state.intent == "planner"
    assert len(state.messages) == 1
