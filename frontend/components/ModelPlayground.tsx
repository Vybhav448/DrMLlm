// Model playground component for LLM chat interface
'use client';

import { useState } from 'react';
import { apiClient } from '@/lib/api';
import { Input } from '@/components/ui/Input';
import { Button } from '@/components/ui/Button';

interface Message {
  role: 'user' | 'assistant';
  content: string;
}

interface ModelPlaygroundProps {
  deploymentId: string;
  backend: string;
}

export function ModelPlayground({ deploymentId, backend }: ModelPlaygroundProps) {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSend = async () => {
    if (!input.trim() || loading) return;

    const userMessage: Message = { role: 'user', content: input };
    setMessages((prev) => [...prev, userMessage]);
    setInput('');
    setLoading(true);

    try {
      const response = await apiClient.chatCompletion(deploymentId, {
        model: deploymentId,
        messages: [...messages, userMessage].map((m) => ({
          role: m.role,
          content: m.content,
        })),
        temperature: 0.7,
      });

      const assistantMessage: Message = {
        role: 'assistant',
        content: response.choices?.[0]?.message?.content || 'No response',
      };

      setMessages((prev) => [...prev, assistantMessage]);
    } catch (error) {
      console.error('Prediction error:', error);
      const errorMessage: Message = {
        role: 'assistant',
        content: 'Error: Failed to get prediction',
      };
      setMessages((prev) => [...prev, errorMessage]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex flex-col h-full">
      <div className="flex-1 overflow-y-auto p-4 space-y-4 bg-[var(--chat-bg)]">
        {messages.length === 0 && (
          <div className="text-center theme-muted mt-8">
            Start a conversation with your model
          </div>
        )}
        {messages.map((message, index) => (
          <div
            key={index}
            className={`flex ${
              message.role === 'user' ? 'justify-end' : 'justify-start'
            }`}
          >
            <div
              className={`max-w-[80%] rounded-lg p-3 ${
                message.role === 'user'
                  ? 'bg-[var(--btn-primary-bg)] text-[color:var(--btn-primary-text)] shadow-[0_0_20px_-10px_rgba(56,189,248,0.8)]'
                  : 'border border-[color:var(--card-border)] bg-[var(--card-bg)] text-[color:var(--text-primary)] backdrop-blur'
              }`}
            >
              {message.content}
            </div>
          </div>
        ))}
        {loading && (
          <div className="flex justify-start">
            <div className="rounded-lg border border-[color:var(--card-border)] bg-[var(--card-bg)] p-3 text-[color:var(--text-secondary)] backdrop-blur">
              Thinking...
            </div>
          </div>
        )}
      </div>
      <div className="border-t border-[color:var(--card-border)] bg-[var(--card-bg)] p-4 backdrop-blur">
        <div className="flex gap-2">
          <Input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={(e) => e.key === 'Enter' && handleSend()}
            placeholder="Type your message..."
            disabled={loading}
          />
          <Button onClick={handleSend} disabled={loading || !input.trim()}>
            Send
          </Button>
        </div>
      </div>
    </div>
  );
}
