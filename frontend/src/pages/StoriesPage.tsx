import { useEffect, useState } from "react";
import { api, ApiClientError } from "../api/client";
import type { StoryAddResponse, StoryGroup } from "../api/types";
import { ClusterView } from "../components/ClusterView";
import { SearchBox } from "../components/SearchBox";

interface Props {
  onSwitchToDemo: () => void;
}

export function StoriesPage({ onSwitchToDemo }: Props) {
  const [text, setText] = useState("");
  const [queryLang, setQueryLang] = useState("auto");
  const [stories, setStories] = useState<StoryGroup[]>([]);
  const [lastResult, setLastResult] = useState<StoryAddResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const loadStories = () => {
    api
      .stories()
      .then((res) => setStories(res.stories))
      .catch(() => null);
  };

  useEffect(() => {
    loadStories();
  }, []);

  const handleAdd = async () => {
    const trimmed = text.trim();
    if (!trimmed) {
      setError("Please enter a message to group into a story.");
      return;
    }
    setLoading(true);
    setError(null);
    try {
      const res = await api.addStoryItem(trimmed, queryLang);
      setLastResult(res);
      setText("");
      loadStories();
    } catch (err) {
      if (err instanceof ApiClientError && err.status === 503) {
        onSwitchToDemo();
        setError("Live API unavailable — adding new uncached stories requires a live Param 2 key.");
      } else {
        setError(err instanceof Error ? err.message : "Could not add story item.");
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <h1 className="hero-title">Grouped Stories</h1>
      <p className="muted">
        Messages with similar meaning and no conflicting numbers/negation are grouped into one
        story cluster across languages.
      </p>

      <SearchBox
        text={text}
        onTextChange={setText}
        queryLang={queryLang}
        onLangChange={setQueryLang}
        onSubmit={handleAdd}
        loading={loading}
        submitLabel="Add to stories"
      />

      {error ? (
        <div className="banner error" role="alert">
          <span>{error}</span>
        </div>
      ) : null}

      {lastResult ? (
        <div className="banner live" role="status">
          <span>
            {lastResult.is_new_story
              ? `Created new Story #${lastResult.cluster_id}`
              : `Joined Story #${lastResult.cluster_id} (similarity ${lastResult.similarity.toFixed(3)})`}
          </span>
          <span className="small">Languages: {lastResult.languages.join(", ")}</span>
        </div>
      ) : null}

      <ClusterView stories={stories} />
    </div>
  );
}
