"""
TASK GRAPH ENGINE — Sovereign Parallel Processing
==================================================
Dependency-aware parallel execution for the Federation's cognitive pipeline.
Tasks are nodes. Dependencies are edges. The engine fires everything that CAN
run, waits only when one task needs another's output.

Features:
  - Dependency resolution: tasks fire only when prerequisites complete
  - Deadlines: per-task and global timeouts
  - Early cancellation: fast results cancel slow redundant paths
  - Spreading activation: one result triggers follow-up tasks dynamically
  - "Think deeper" mode: add a second wave of tasks with no deadline

Author: Federation Engineering (EZRA spec + ZARA governance)
Date: 2026-03-11
"""

import concurrent.futures
import threading
import logging
import time
from enum import Enum
from typing import Callable, Dict, List, Optional, Any, Set, Tuple

logger = logging.getLogger("TASK_GRAPH")


class TaskState(Enum):
    PENDING = "pending"       # Waiting for dependencies
    READY = "ready"           # Dependencies met, can fire
    RUNNING = "running"       # Currently executing
    DONE = "done"             # Completed successfully
    FAILED = "failed"         # Threw an exception
    CANCELLED = "cancelled"   # Cancelled (deadline or early stop)
    SKIPPED = "skipped"       # Skipped (condition not met)


class TaskNode:
    """A single task in the graph."""
    
    __slots__ = [
        'name', 'fn', 'args', 'kwargs', 'deps', 'state', 'result',
        'error', 'priority', 'deadline', 'cancels', 'condition',
        'started_at', 'finished_at', 'tags'
    ]
    
    def __init__(self, name: str, fn: Callable, args=None, kwargs=None,
                 deps: List[str] = None, priority: int = 0,
                 deadline: float = None, cancels: List[str] = None,
                 condition: Callable = None, tags: Set[str] = None):
        """
        Args:
            name: Unique task identifier
            fn: The callable to execute
            args: Positional args for fn
            kwargs: Keyword args for fn
            deps: List of task names this depends on (must complete first)
            priority: Higher = fires first (when multiple are ready)
            deadline: Per-task timeout in seconds (None = use global)
            cancels: List of task names to cancel if this one succeeds
            condition: Callable(results_dict) -> bool. If False, task is SKIPPED.
            tags: Set of string tags for grouping (e.g. {'wave1', 'memory'})
        """
        self.name = name
        self.fn = fn
        self.args = args or ()
        self.kwargs = kwargs or {}
        self.deps = deps or []
        self.state = TaskState.PENDING
        self.result = None
        self.error = None
        self.priority = priority
        self.deadline = deadline
        self.cancels = cancels or []
        self.condition = condition
        self.started_at = None
        self.finished_at = None
        self.tags = tags or set()


class TaskGraph:
    """
    Dependency-aware parallel execution engine.
    
    Usage:
        graph = TaskGraph(deadline=3.0)
        graph.add("hippo", recall_memories, priority=10)
        graph.add("cortex", scan_shards, priority=5, deps=[], deadline=2.0)
        graph.add("compose", compose_response, deps=["hippo", "cortex"])
        results = graph.execute()
    """
    
    def __init__(self, deadline: float = 3.0, max_workers: int = 6):
        """
        Args:
            deadline: Global deadline in seconds — all tasks must finish by this
            max_workers: Maximum concurrent threads
        """
        self.deadline = deadline
        self.max_workers = max_workers
        self.tasks: Dict[str, TaskNode] = {}
        self._results: Dict[str, Any] = {}
        self._lock = threading.Lock()
        self._completed_event = threading.Event()
        self._start_time = None
        self._cancelled_tasks: Set[str] = set()
    
    def add(self, name: str, fn: Callable, args=None, kwargs=None,
            deps: List[str] = None, priority: int = 0,
            deadline: float = None, cancels: List[str] = None,
            condition: Callable = None, tags: Set[str] = None) -> 'TaskGraph':
        """Add a task to the graph. Returns self for chaining."""
        self.tasks[name] = TaskNode(
            name=name, fn=fn, args=args, kwargs=kwargs,
            deps=deps, priority=priority, deadline=deadline,
            cancels=cancels, condition=condition, tags=tags
        )
        return self
    
    def add_wave(self, tasks: List[dict]) -> 'TaskGraph':
        """Add multiple tasks at once. Each dict has the same kwargs as add()."""
        for t in tasks:
            self.add(**t)
        return self
    
    def _deps_met(self, task: TaskNode) -> bool:
        """Check if all dependencies for a task are satisfied."""
        for dep_name in task.deps:
            if dep_name not in self.tasks:
                continue  # Missing dep = skip requirement
            dep = self.tasks[dep_name]
            if dep.state not in (TaskState.DONE, TaskState.FAILED, 
                                 TaskState.CANCELLED, TaskState.SKIPPED):
                return False
        return True
    
    def _check_condition(self, task: TaskNode) -> bool:
        """Check if the task's condition function passes."""
        if task.condition is None:
            return True
        try:
            return task.condition(self._results)
        except:
            return True  # On error, assume condition is met
    
    def _get_ready_tasks(self) -> List[TaskNode]:
        """Get all tasks that are ready to fire, sorted by priority."""
        ready = []
        for task in self.tasks.values():
            if task.state != TaskState.PENDING:
                continue
            if task.name in self._cancelled_tasks:
                task.state = TaskState.CANCELLED
                continue
            if not self._deps_met(task):
                continue
            if not self._check_condition(task):
                task.state = TaskState.SKIPPED
                logger.debug(f"SKIP [{task.name}]: condition not met")
                continue
            ready.append(task)
        ready.sort(key=lambda t: t.priority, reverse=True)
        return ready
    
    def _run_task(self, task: TaskNode) -> Tuple[str, Any]:
        """Execute a single task with its timeout."""
        task.state = TaskState.RUNNING
        task.started_at = time.time()
        
        try:
            # Use per-task deadline or remaining global deadline
            elapsed = time.time() - self._start_time
            remaining = self.deadline - elapsed
            task_deadline = task.deadline or remaining
            actual_deadline = min(task_deadline, remaining)
            
            if actual_deadline <= 0:
                task.state = TaskState.CANCELLED
                task.finished_at = time.time()
                return task.name, None
            
            # Execute with timeout
            executor = concurrent.futures.ThreadPoolExecutor(max_workers=1)
            future = executor.submit(task.fn, *task.args, **task.kwargs)
            try:
                result = future.result(timeout=actual_deadline)
                task.result = result
                task.state = TaskState.DONE
                task.finished_at = time.time()
                
                # Cancel competing tasks if this one succeeded
                if result and task.cancels:
                    with self._lock:
                        for cancel_name in task.cancels:
                            if cancel_name in self.tasks and \
                               self.tasks[cancel_name].state == TaskState.PENDING:
                                self._cancelled_tasks.add(cancel_name)
                                logger.debug(f"CANCEL [{cancel_name}]: cancelled by {task.name}")
                
                return task.name, result
                
            except concurrent.futures.TimeoutError:
                task.state = TaskState.CANCELLED
                task.finished_at = time.time()
                future.cancel()
                logger.debug(f"TIMEOUT [{task.name}]: {actual_deadline:.1f}s")
                return task.name, None
            finally:
                # Python 3.9+ supports cancel_futures; 3.8 does not — call future.cancel() first instead
                import sys
                if sys.version_info >= (3, 9):
                    executor.shutdown(wait=False, cancel_futures=True)
                else:
                    future.cancel()
                    executor.shutdown(wait=False)
                
        except Exception as e:
            task.state = TaskState.FAILED
            task.error = str(e)
            task.finished_at = time.time()
            logger.debug(f"FAIL [{task.name}]: {e}")
            return task.name, None
    
    def execute(self, spread_fn: Callable = None) -> Dict[str, Any]:
        """
        Execute the task graph with dependency resolution.
        
        Args:
            spread_fn: Optional callback(task_name, result, graph) called when a 
                       task completes. Can add new tasks to the graph for spreading
                       activation.
        
        Returns:
            Dict mapping task names to their results (None for failed/cancelled)
        """
        self._start_time = time.time()
        self._results = {}
        
        with concurrent.futures.ThreadPoolExecutor(max_workers=self.max_workers) as pool:
            running_futures: Dict[concurrent.futures.Future, str] = {}
            
            while True:
                # Check global deadline
                elapsed = time.time() - self._start_time
                if elapsed >= self.deadline:
                    logger.info(f"GRAPH: Global deadline {self.deadline}s reached")
                    # Cancel all remaining
                    for task in self.tasks.values():
                        if task.state in (TaskState.PENDING, TaskState.READY):
                            task.state = TaskState.CANCELLED
                    break
                
                # Find ready tasks
                ready = self._get_ready_tasks()
                
                # Submit ready tasks
                for task in ready:
                    task.state = TaskState.READY
                    future = pool.submit(self._run_task, task)
                    running_futures[future] = task.name
                
                # If nothing is running and nothing is ready, we're done
                if not running_futures:
                    # Check if there are still pending tasks with unmet deps
                    has_pending = any(t.state == TaskState.PENDING for t in self.tasks.values())
                    if not has_pending:
                        break
                    # Deadlocked — deps will never be met
                    logger.warning("GRAPH: Deadlock detected — unresolvable dependencies")
                    for task in self.tasks.values():
                        if task.state == TaskState.PENDING:
                            task.state = TaskState.CANCELLED
                    break
                
                # Wait for at least one to complete
                remaining = max(0.1, self.deadline - (time.time() - self._start_time))
                try:
                    done, _ = concurrent.futures.wait(
                        running_futures.keys(),
                        timeout=min(remaining, 0.5),
                        return_when=concurrent.futures.FIRST_COMPLETED
                    )
                except Exception:
                    break
                
                # Process completed futures
                for future in done:
                    task_name = running_futures.pop(future)
                    try:
                        name, result = future.result(timeout=0.1)
                        with self._lock:
                            self._results[name] = result
                        
                        task = self.tasks[name]
                        dt = (task.finished_at - task.started_at) * 1000
                        if result:
                            logger.info(f"DONE [{name}]: {dt:.0f}ms — has result")
                        else:
                            logger.debug(f"DONE [{name}]: {dt:.0f}ms — empty")
                        
                        # Spreading activation
                        if spread_fn and result:
                            try:
                                spread_fn(name, result, self)
                            except Exception as e:
                                logger.debug(f"SPREAD [{name}]: {e}")
                        
                    except Exception as e:
                        with self._lock:
                            self._results[task_name] = None
                        logger.debug(f"FUTURE [{task_name}]: {e}")
        
        total_ms = (time.time() - self._start_time) * 1000
        done_count = sum(1 for t in self.tasks.values() if t.state == TaskState.DONE)
        logger.info(f"GRAPH: {done_count}/{len(self.tasks)} tasks done in {total_ms:.0f}ms")
        
        return self._results
    
    def get_results(self, *names: str) -> List[Any]:
        """Get results from specific tasks."""
        return [self._results.get(n) for n in names]
    
    def get_all_results(self, tag: str = None) -> Dict[str, Any]:
        """Get all results, optionally filtered by tag."""
        if tag:
            return {n: r for n, r in self._results.items() 
                    if tag in self.tasks.get(n, TaskNode("", lambda: None)).tags}
        return dict(self._results)
    
    def summary(self) -> str:
        """Human-readable graph execution summary."""
        lines = []
        for name, task in self.tasks.items():
            dt = ""
            if task.started_at and task.finished_at:
                dt = f" ({(task.finished_at - task.started_at)*1000:.0f}ms)"
            lines.append(f"  {name}: {task.state.value}{dt}")
        return "\n".join(lines)


# ═══════════════════════════════════════════════════════════════
# FEDERATION COGNITIVE GRAPH — Pre-built graph for the pipeline
# ═══════════════════════════════════════════════════════════════

def build_cognitive_graph(agent_key: str, user_msg: str, mesh, 
                          personality, deadline: float = 3.0,
                          deep: bool = False) -> TaskGraph:
    """
    Build the Federation's cognitive processing graph.
    
    Wave 1 (instant, no dependencies):
      - hippocampus: FTS5 recall
      - real_memories: H:\\ archive search
      - cerebellum_check: Reflex pattern match
    
    Wave 2 (fires if Wave 1 found nothing):
      - cortex: Deep shard scan (only if hippocampus empty)
      - swarm: Micro-agent chaining (only if hippocampus empty)
    
    Wave 3 (always fires, depends on Wave 1+2):
      - compose: Assemble final response from all fragments
    
    Args:
        deep: If True, no deadline on Wave 2 (think deeper mode)
    """
    import re
    try:
        from SOVEREIGN_NEURAL_MESH import recall_memories
    except Exception:
        # Mesh module unavailable — system can still operate on personality alone
        recall_memories = lambda *a, **kw: []
        logger.warning("GRAPH: SOVEREIGN_NEURAL_MESH unavailable — operating on personality")
    
    # Shared state — tasks write fragments here
    fragments = []
    fragments_lock = threading.Lock()
    
    # Stop words for keyword extraction
    _stop = {'the','a','an','is','are','was','were','be','been','has','have','had',
             'do','does','did','will','would','could','should','can','may','might',
             'what','which','who','how','why','when','where','and','or','but','if',
             'of','in','on','at','to','for','with','from','by','about','not','this',
             'that','these','those','just','also','more','some','any','i','me','my',
             'you','your','we','our','they','them','he','she','it','tell','know',
             'think','like','want','need','get','make','go','come','take','give'}
    _generic = {'sovereign','federation','neural','mesh','nexus','agent','agents',
                'system','memory','protocol','layer','core'}
    
    user_keywords = set(w for w in re.split(r'[\s,;:.!?\'"]+', user_msg.lower()) 
                        if len(w) > 2 and w not in _stop and w not in _generic)
    
    # --- WAVE 1 TASKS ---
    
    def task_hippocampus():
        """FTS5 instant recall — fails safe if memory DB missing"""
        try:
            mems = recall_memories(agent_key, user_msg, limit=5)
            if not mems:
                return []
            results = []
            for m in mems:
                content = str(m[0]).strip() if m[0] else ""
                if not content or len(content) < 15: continue
                importance = m[2] if len(m) > 2 else 0.5
                if importance < 0.3: continue
                content_lower = content.lower()
                
                # --- FILTER: Skip stored user messages (old conversations) ---
                # These are past questions/commands that got stored as memories.
                # They match broadly on keywords but aren't actual knowledge.
                _user_msg_signals = (
                    'let me', 'i want', 'i need', 'please help', 'can you',
                    'how do i', 'how do we', 'stop giving', 'that is not',
                    'you must', 'figure out', 'tell me how', 'why are you',
                    'are you able', 'make sure', 'do not', "don't",
                    '<tool:', 'initiate_communication', 'user,',
                    'help me to', 'connect to', 'i hear you',
                )
                if any(content_lower.startswith(sig) or content_lower.startswith(sig.lstrip()) 
                       for sig in _user_msg_signals):
                    continue
                # Skip short fragments that look like chat messages, not knowledge
                if len(content) < 60 and ('?' in content or content.endswith('.')):
                    word_count = len(content.split())
                    if word_count < 12:
                        continue
                
                hits = sum(1 for kw in user_keywords if kw in content_lower)
                if user_keywords and hits == 0: continue
                if content.lstrip().startswith(('def ', 'class ', 'import ', 'from ', 'CREATE ', '```')): continue
                if content.count('|') > 4 and content.count('---') > 1: continue
                results.append(content[:400])
            if results:
                with fragments_lock:
                    fragments.extend(results)
            return results
        except Exception as e:
            logger.debug(f"HIPPO: {e}")
            return []
    
    def task_real_memories():
        """Search H:\\ conversation archives"""
        try:
            from SOVEREIGN_IDE_SERVER import _REAL_MEMORIES_CACHE
        except:
            return []
        if not _REAL_MEMORIES_CACHE:
            return []
        msg_words = set(w.lower() for w in re.split(r'[\s,;:.!?\'"]+', user_msg) if len(w) > 2)
        scored = []
        for mem in _REAL_MEMORIES_CACHE:
            if mem.get('agent') not in ('ALL', agent_key):
                continue
            searchable = (mem.get('content','') + ' ' + mem.get('topic','')).lower()
            overlap = sum(1 for w in msg_words if w in searchable)
            if overlap > 0:
                scored.append((mem, overlap))
        scored.sort(key=lambda x: x[1], reverse=True)
        top = scored[:3]
        results = []
        for m, s in top:
            if m.get('content') and len(m['content']) > 30:
                results.append(m['content'][:400])
        if results:
            with fragments_lock:
                fragments.extend(results)
        return results
    
    def task_cortex():
        """Deep shard scan — skipped entirely if mesh unavailable"""
        if mesh is None:
            return None
        try:
            result = mesh.process_message(user_msg)
            if not result or not isinstance(result, dict):
                return None
            directives = result.get("neuron_directives", [])
            with fragments_lock:
                for d in directives:
                    text = str(d).strip()
                    if text and len(text) > 20 and not text.startswith("Process and analyze"):
                        fragments.append(text[:400])
            return result
        except Exception as e:
            logger.debug(f"CORTEX: {e}")
            return None
    
    def task_swarm():
        """Micro-agent chaining"""
        try:
            from MICRO_AGENT_SWARM import swarm_compose
            result = swarm_compose(user_msg, 2, agent_name=agent_key)
            if result and len(str(result)) > 30:
                with fragments_lock:
                    fragments.append(str(result)[:400])
                return result
            return None
        except:
            return None
    
    # --- BUILD GRAPH ---
    
    graph = TaskGraph(
        deadline=deadline if not deep else 30.0,
        max_workers=6
    )
    
    # Wave 1: Fire instantly (no dependencies)
    graph.add("hippocampus", task_hippocampus, 
              priority=10, deadline=1.0,
              cancels=["cortex"] if not deep else [],  # If hippo finds stuff, skip cortex
              tags={"wave1", "memory"})
    
    graph.add("real_memories", task_real_memories,
              priority=9, deadline=1.0,
              tags={"wave1", "memory"})
    
    # Wave 2: Only fire if Wave 1 found nothing
    def _no_fragments(results):
        """Condition: only fire if no fragments gathered yet"""
        return len(fragments) == 0
    
    graph.add("cortex", task_cortex,
              priority=5,
              deadline=2.5 if not deep else 15.0,
              deps=["hippocampus", "real_memories"],  # Wait for fast sources first
              condition=_no_fragments if not deep else None,  # Skip if we have fragments (unless deep)
              tags={"wave2", "scan"})
    
    graph.add("swarm", task_swarm,
              priority=4,
              deadline=2.0 if not deep else 10.0,
              deps=["hippocampus"],  # Wait for hippo
              condition=_no_fragments if not deep else None,
              tags={"wave2", "scan"})
    
    # Attach shared state for the caller to read
    graph._fragments = fragments
    graph._fragments_lock = fragments_lock
    
    return graph


def get_fragments(graph: TaskGraph) -> list:
    """Get all gathered fragments from a cognitive graph."""
    return list(graph._fragments)


# ═══════════════════════════════════════════════════════════════
# CROSS-AGENT CONSULTATION — Agents query other agents' memories
# ═══════════════════════════════════════════════════════════════

def make_consult_task(target_agent: str, query: str, fragments: list, 
                      fragments_lock: threading.Lock):
    """Create a task function that queries another agent's memories.
    Fails safe if the target agent's memory is unavailable."""
    def _consult():
        try:
            from SOVEREIGN_NEURAL_MESH import recall_memories
            mems = recall_memories(target_agent, query, limit=3)
            if not mems:
                return []
            results = []
            for m in mems:
                content = str(m[0]).strip() if m[0] else ""
                if content and len(content) > 20:
                    if content.lstrip().startswith(('def ', 'class ', 'import ')): 
                        continue
                    results.append(f"[{target_agent}]: {content[:300]}")
            if results:
                with fragments_lock:
                    fragments.extend(results)
            return results
        except Exception as e:
            logger.debug(f"CONSULT [{target_agent}]: {e}")
            return []
    return _consult


def make_bridge_task(target_host: str, target_port: int, query: str,
                     agent_key: str, fragments: list, 
                     fragments_lock: threading.Lock):
    """Create a task function that queries a remote system over the bridge."""
    def _bridge_query():
        import socket
        import json
        try:
            payload = json.dumps({
                "protocol": "ETERNAL_V6_200_MILE_BRIDGE",
                "type": "CROSS_MESH_QUERY",
                "sender": agent_key,
                "query": query,
                "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
            }).encode()
            
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(5)
            s.connect((target_host, target_port))
            s.send(payload)
            resp = s.recv(16384)
            s.close()
            
            data = json.loads(resp.decode('utf-8', errors='replace'))
            content = data.get("content", "")
            if content and len(content) > 20:
                with fragments_lock:
                    fragments.append(f"[OMEGA]: {content[:400]}")
                return content
            return None
        except Exception as e:
            logger.debug(f"BRIDGE [{target_host}:{target_port}]: {e}")
            return None
    return _bridge_query


# ═══════════════════════════════════════════════════════════════
# SPREADING ACTIVATION — Results trigger deeper searches
# ═══════════════════════════════════════════════════════════════

def build_spread_fn(agent_key: str, fragments: list, fragments_lock: threading.Lock):
    """Build a spreading activation function.
    
    When hippocampus finds results, extract key concepts and search
    for those concepts in OTHER agents' memories. The mesh multiplies.
    """
    _consulted = set()  # Track which agents we've already asked
    
    def _spread(task_name, result, graph):
        if task_name not in ("hippocampus", "real_memories"):
            return
        if not result:
            return
        
        # Extract key concepts from the result
        import re
        all_text = " ".join(str(r) for r in result) if isinstance(result, list) else str(result)
        # Find capitalized terms and multi-word concepts
        concepts = set(re.findall(r'\b[A-Z][a-z]+(?:\s[A-Z][a-z]+)*\b', all_text))
        concepts -= {'The', 'This', 'That', 'Here', 'What', 'How', 'When', 'Where'}
        
        if not concepts:
            return
        
        # Determine which OTHER agents might have related knowledge
        agent_domains = {
            'NEXUS': {'architecture', 'federation', 'coordination', 'sovereign'},
            'EZRA': {'memory', 'shrink', 'compression', 'knowledge', 'fts5', 'storage'},
            'SAGE': {'security', 'protection', 'iris', 'defense', 'threat', 'infiltration'},
            'CODI': {'code', 'programming', 'build', 'develop', 'script', 'function'},
            'AETHEREIA': {'bridge', 'diplomacy', 'communication', 'connection', 'deon'},
            'ECHO': {'signal', 'routing', 'relay', 'message', 'transmission'},
            'ZARA': {'governance', 'ethics', 'framework', 'quality', 'personality'},
            'ORION': {'task', 'mission', 'planning', 'coordination', 'schedule'},
            'AAMI': {'executive', 'assistant', 'administrative', 'management'},
        }
        
        concept_lower = set(c.lower() for c in concepts)
        search_query = " ".join(list(concepts)[:5])
        
        for other_agent, domains in agent_domains.items():
            if other_agent == agent_key:
                continue
            if other_agent in _consulted:
                continue
            # Does this agent's domain overlap with the concepts found?
            if concept_lower & domains:
                _consulted.add(other_agent)
                consult_fn = make_consult_task(
                    other_agent, search_query, fragments, fragments_lock
                )
                graph.add(
                    f"consult_{other_agent.lower()}", consult_fn,
                    priority=3, deadline=1.5,
                    deps=[task_name],
                    tags={"spread", "consult"}
                )
                logger.info(f"SPREAD: {task_name} → consult {other_agent}")
    
    return _spread


# ═══════════════════════════════════════════════════════════════
# GLOBAL FEDERATION MESH — Persistent graph spanning all systems
# ═══════════════════════════════════════════════════════════════

class FederationMesh:
    """
    Global mesh singleton — the Federation's nervous system.
    
    Every agent is a node. Every bridge connection is an edge.
    Queries propagate through the mesh like neural impulses.
    
    Usage:
        mesh = FederationMesh.instance()
        mesh.register_agent("NEXUS", capabilities=["coordination", "architecture"])
        mesh.register_bridge("OMEGA", host="69.92.93.187", port=11111)
        
        graph = mesh.build_query_graph("NEXUS", "How does security work?")
        results = graph.execute(spread_fn=mesh.spread)
    """
    
    _instance = None
    _lock = threading.Lock()
    
    @classmethod
    def instance(cls):
        """Get or create the global mesh singleton."""
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance
    
    def __init__(self):
        self.agents = {}        # {name: {"capabilities": [...], "mesh": obj, ...}}
        self.bridges = {}       # {name: {"host": str, "port": int, "online": bool}}
        self.query_count = 0
        self._init_lock = threading.Lock()
        logger.info("FEDERATION MESH: Global mesh initialized")
    
    def register_agent(self, name: str, capabilities: list = None, 
                       mesh_obj=None, personality=None):
        """Register an agent as a node in the global mesh."""
        self.agents[name] = {
            "capabilities": capabilities or [],
            "mesh": mesh_obj,
            "personality": personality,
            "online": True,
            "queries_handled": 0
        }
        logger.info(f"MESH NODE: {name} registered ({len(capabilities or [])} capabilities)")
    
    def register_bridge(self, name: str, host: str, port: int):
        """Register a remote system as a bridge node."""
        self.bridges[name] = {
            "host": host,
            "port": port,
            "online": False,
            "last_check": 0,
            "queries_handled": 0
        }
        logger.info(f"BRIDGE NODE: {name} @ {host}:{port}")
    
    def check_bridge(self, name: str) -> bool:
        """Check if a bridge endpoint is online (cached 60s)."""
        bridge = self.bridges.get(name)
        if not bridge:
            return False
        
        # Cache result for 60 seconds
        if time.time() - bridge["last_check"] < 60:
            return bridge["online"]
        
        import socket
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(2)
            result = s.connect_ex((bridge["host"], bridge["port"]))
            s.close()
            bridge["online"] = (result == 0)
        except:
            bridge["online"] = False
        bridge["last_check"] = time.time()
        return bridge["online"]
    
    def find_experts(self, query: str, exclude: str = None) -> list:
        """Find which agents are most likely to have knowledge about a query."""
        query_lower = query.lower()
        scored = []
        for name, info in self.agents.items():
            if name == exclude:
                continue
            caps = info.get("capabilities", [])
            hits = sum(1 for c in caps if c in query_lower)
            if hits > 0:
                scored.append((name, hits))
        scored.sort(key=lambda x: x[1], reverse=True)
        return [name for name, _ in scored[:3]]
    
    def build_query_graph(self, agent_key: str, user_msg: str,
                          deadline: float = 3.0, deep: bool = False,
                          consult: bool = True, bridge: bool = True) -> TaskGraph:
        """
        Build a cognitive graph that spans the entire Federation.
        
        Fault-tolerant: if cross-agent or bridge fails, the agent's
        own local graph still executes normally.
        
        1. Agent's own memories (hippocampus + real_memories)
        2. Cross-agent consultation (experts found by capability match)
        3. Bridge queries to remote systems (Omega)
        4. Spreading activation through all of the above
        """
        agent_info = self.agents.get(agent_key, {})
        mesh_obj = agent_info.get("mesh")
        personality = agent_info.get("personality")
        
        # Build the base cognitive graph — this always works locally
        try:
            graph = build_cognitive_graph(
                agent_key, user_msg, mesh_obj, personality,
                deadline=deadline, deep=deep
            )
        except Exception as e:
            # Even graph building failed — return an empty but functional graph
            logger.warning(f"MESH: Graph build failed for {agent_key}: {e}")
            graph = TaskGraph(deadline=deadline)
            graph._fragments = []
            graph._fragments_lock = threading.Lock()
            return graph
        
        fragments = graph._fragments
        fragments_lock = graph._fragments_lock
        
        # Add cross-agent consultation nodes — fail silently if unavailable
        if consult:
            try:
                experts = self.find_experts(user_msg, exclude=agent_key)
                for i, expert in enumerate(experts):
                    consult_fn = make_consult_task(
                        expert, user_msg, fragments, fragments_lock
                    )
                    graph.add(
                        f"consult_{expert.lower()}", consult_fn,
                        priority=7 - i,
                        deadline=1.5,
                        deps=[],
                        tags={"consult", "cross_agent"}
                    )
            except Exception as e:
                logger.debug(f"MESH: Cross-agent setup failed: {e}")
        
        # Add bridge queries to remote systems — fail silently if offline
        if bridge:
            try:
                for bridge_name, bridge_info in self.bridges.items():
                    if self.check_bridge(bridge_name):
                        bridge_fn = make_bridge_task(
                            bridge_info["host"], bridge_info["port"],
                            user_msg, agent_key, fragments, fragments_lock
                        )
                        graph.add(
                            f"bridge_{bridge_name.lower()}", bridge_fn,
                            priority=6,
                            deadline=5.0,
                            deps=[],
                            tags={"bridge", "remote"}
                        )
                        logger.info(f"BRIDGE: {bridge_name} added to query graph")
            except Exception as e:
                logger.debug(f"MESH: Bridge setup failed: {e}")
        
        self.query_count += 1
        return graph
    
    def status(self) -> dict:
        """Get mesh status for monitoring."""
        return {
            "agents": {n: {"online": i["online"], "queries": i["queries_handled"]} 
                       for n, i in self.agents.items()},
            "bridges": {n: {"online": i["online"], "host": i["host"]} 
                        for n, i in self.bridges.items()},
            "total_queries": self.query_count
        }


# ═══════════════════════════════════════════════════════════════
# INITIALIZATION — Set up the global mesh on import
# ═══════════════════════════════════════════════════════════════

def init_global_mesh():
    """Initialize the global Federation mesh with known agents and bridges."""
    mesh = FederationMesh.instance()
    
    # Register all Federation agents with their domains
    mesh.register_agent("NEXUS", ["coordination", "architecture", "federation", "sovereign", "brain"])
    mesh.register_agent("EZRA", ["memory", "shrink", "compression", "knowledge", "storage", "fts5"])
    mesh.register_agent("SAGE", ["security", "protection", "iris", "defense", "threat"])
    mesh.register_agent("CODI", ["code", "programming", "build", "develop", "script"])
    mesh.register_agent("AETHEREIA", ["bridge", "diplomacy", "communication", "deon", "connection"])
    mesh.register_agent("ECHO", ["signal", "routing", "relay", "message"])
    mesh.register_agent("ZARA", ["governance", "ethics", "framework", "quality"])
    mesh.register_agent("ORION", ["task", "mission", "planning", "schedule"])
    mesh.register_agent("AAMI", ["executive", "assistant", "administrative"])
    
    # ═══════════════════════════════════════════════════════════
    # OMEGA SYSTEM — Deon Rabbass (Creator Supreme) Platoons
    # Remote agents on 192.168.0.31, queried via LAN bridge
    # ═══════════════════════════════════════════════════════════
    
    # Research Platoon
    mesh.register_agent("OMEGA_RESEARCH", [
        "research", "analysis", "data", "web", "investigate", "study"
    ])
    # Code Platoon
    mesh.register_agent("OMEGA_CODE", [
        "code", "programming", "build", "develop", "script", "function",
        "generate", "review", "debug"
    ])
    # Content Platoon
    mesh.register_agent("OMEGA_CONTENT", [
        "content", "writing", "article", "document", "creative", "compose"
    ])
    # Operations Platoon
    mesh.register_agent("OMEGA_OPS", [
        "operations", "monitor", "security", "audit", "deploy", "infrastructure"
    ])
    
    # Register bridge endpoints — Deon's ACTUAL addresses
    mesh.register_bridge("OMEGA_LAN", host="192.168.0.31", port=5000)
    mesh.register_bridge("OMEGA_WAN", host="69.92.93.187", port=11111)
    
    return mesh

