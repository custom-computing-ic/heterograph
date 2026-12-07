# Changelog

## 2.2

- Fixed: queries can nest. A `path_check` or `match_filter` callback may run
  another query on the same graph; the running query's state in `g.pmap`
  (`dfs.depths`, `dfs.root_depth`, `dfs.fd`, `dfs.gd`) is restored when the
  inner query ends. Before, the inner query removed it and the outer query
  failed with `KeyError: 'dfs.depths'`.
- Fixed: a callback that raises no longer leaves the query state in `g.pmap`.
- `QueryProcessorDFS.STATE_KEYS` lists the state keys readable from callbacks.

## 2.1

First version recorded in this changelog.

- Build and manipulate heterogeneous directed graphs with properties on graphs, vertices, and edges.
- Query graph topology and neighbours, and traverse graphs using depth-first search.
- Visualize graphs with an interactive web viewer, notebook displays, and Graphviz rendering.
- Fixed web viewer icons and shutdown behaviour.
- Support development environments on Linux x86-64 and Apple Silicon macOS.
- Provide Conda packaging and documentation notebooks with examples.
