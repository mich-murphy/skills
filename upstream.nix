{
  pstack = {
    license = "pstack/LICENSE";
    skills = {
      correct = "pstack/skills/correct";
      no-comments = "pstack/skills/no-comments";
      no-prose = "pstack/skills/no-prose";
    };
    agents.comment-sicko = "pstack/agents/comment-sicko.md";
  };
  honeycomb-skills = {
    license = "LICENSE";
    skills = {
      otel-genai-instrumentation = "honeycomb/skills/otel-genai-instrumentation";
      otel-instrumentation = "honeycomb/skills/otel-instrumentation";
      production-investigation = "honeycomb/skills/production-investigation";
    };
  };
  hegel-skill = {
    license = "LICENSE";
    skills = {
      hegel = "skills/hegel";
      hegel-review = "skills/hegel-review";
    };
  };
  antithesis-plugin = {
    license = "LICENSE";
    skills.antithesis = "plugins/antithesis/skills/antithesis";
  };
  antithesis-skills = {
    license = "LICENSE";
    skills.antithesis-research = "antithesis-research";
  };
  bombadil = {
    license = "LICENCE";
    skills = {
      fuzzing-with-bombadil = ".agents/skills/fuzzing-with-bombadil";
      investigating-bombadil-failures = ".agents/skills/investigating-bombadil-failures";
      writing-bombadil-specifications = ".agents/skills/writing-bombadil-specifications";
    };
  };
}
