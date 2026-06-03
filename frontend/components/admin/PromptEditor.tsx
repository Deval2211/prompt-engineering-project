"use client";

import { useEffect, useState } from "react";

import { api } from "../../lib/api";
import { PromptSettings } from "../../lib/types";
import { Button } from "../ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "../ui/card";
import { Textarea } from "../ui/textarea";

const emptyPrompt: PromptSettings = {
  id: 0,
  system_prompt: "",
  persona: "",
  business_rules: "",
  knowledge_boundaries: "",
  updated_at: ""
};

export function PromptEditor() {
  const [prompt, setPrompt] = useState<PromptSettings>(emptyPrompt);
  const [status, setStatus] = useState("");

  useEffect(() => {
    api.getPrompts().then(setPrompt).catch(() => undefined);
  }, []);

  const updateField = (key: keyof PromptSettings, value: string) => {
    setPrompt((prev) => ({ ...prev, [key]: value }));
  };

  const handleSave = async () => {
    setStatus("Saving...");
    const updated = await api.updatePrompts({
      system_prompt: prompt.system_prompt,
      persona: prompt.persona,
      business_rules: prompt.business_rules,
      knowledge_boundaries: prompt.knowledge_boundaries
    });
    setPrompt(updated);
    setStatus("Saved");
    setTimeout(() => setStatus(""), 1500);
  };

  return (
    <Card>
      <CardHeader>
        <CardTitle>Prompt Management</CardTitle>
        <p className="text-sm text-slate">Live updates apply immediately to the chat engine.</p>
      </CardHeader>
      <CardContent className="space-y-4">
        <div>
          <label className="text-xs uppercase text-slate">System Prompt</label>
          <Textarea value={prompt.system_prompt} onChange={(e) => updateField("system_prompt", e.target.value)} />
        </div>
        <div>
          <label className="text-xs uppercase text-slate">Persona Definition</label>
          <Textarea value={prompt.persona} onChange={(e) => updateField("persona", e.target.value)} />
        </div>
        <div>
          <label className="text-xs uppercase text-slate">Business Rules</label>
          <Textarea value={prompt.business_rules} onChange={(e) => updateField("business_rules", e.target.value)} />
        </div>
        <div>
          <label className="text-xs uppercase text-slate">Knowledge Boundaries</label>
          <Textarea
            value={prompt.knowledge_boundaries}
            onChange={(e) => updateField("knowledge_boundaries", e.target.value)}
          />
        </div>
        <div className="flex items-center gap-3">
          <Button onClick={handleSave}>Save Updates</Button>
          <span className="text-xs text-slate">{status}</span>
        </div>
      </CardContent>
    </Card>
  );
}
