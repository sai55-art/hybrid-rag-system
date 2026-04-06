"""
Neo4j图数据库操作模块
实现知识图谱的实体创建、关系创建和图谱检索功能
"""
from typing import List, Dict, Any, Optional
from neo4j import GraphDatabase, Driver, Session
from config import settings


class Neo4jStore:
    """Neo4j图数据库操作类"""

    def __init__(
        self,
        uri: Optional[str] = None,
        user: Optional[str] = None,
        password: Optional[str] = None
    ):
        """
        初始化Neo4j连接

        Args:
            uri: Neo4j连接URI
            user: 用户名
            password: 密码
        """
        self.uri = uri or settings.neo4j_uri
        self.user = user or settings.neo4j_user
        self.password = password or settings.neo4j_password

        # 创建驱动
        self.driver: Optional[Driver] = None
        self._connect()

    def _connect(self):
        """连接到Neo4j服务器"""
        print(f"[Neo4j] 正在连接: {self.uri}")
        try:
            self.driver = GraphDatabase.driver(
                self.uri,
                auth=(self.user, self.password)
            )
            # 验证连接
            with self.driver.session() as session:
                session.run("RETURN 1")
            print("[Neo4j] 连接成功")
        except Exception as e:
            print(f"[Neo4j] 连接失败: {e}")
            raise

    def close(self):
        """关闭连接"""
        if self.driver:
            self.driver.close()
            print("[Neo4j] 连接已关闭")

    def create_entity(
        self,
        name: str,
        entity_type: str,
        properties: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        创建实体节点

        Args:
            name: 实体名称
            entity_type: 实体类型（如：Concept, Person, Organization等）
            properties: 实体属性

        Returns:
            创建的实体信息
        """
        if properties is None:
            properties = {}

        # 合并默认属性
        props = {"name": name, **properties}

        with self.driver.session() as session:
            # 使用MERGE避免重复创建
            query = f"""
            MERGE (n:{entity_type} {{name: $name}})
            SET n += $properties
            RETURN n
            """
            result = session.run(
                query,
                name=name,
                properties=props
            )
            record = result.single()
            if record:
                return dict(record["n"])
            return {}

    def create_relation(
        self,
        from_entity: str,
        to_entity: str,
        relation_type: str,
        from_type: str = "Concept",
        to_type: str = "Concept",
        properties: Optional[Dict[str, Any]] = None
    ) -> bool:
        """
        创建实体之间的关系

        Args:
            from_entity: 源实体名称
            to_entity: 目标实体名称
            relation_type: 关系类型（如：RELATED_TO, CONTAINS等）
            from_type: 源实体类型
            to_type: 目标实体类型
            properties: 关系属性

        Returns:
            是否创建成功
        """
        if properties is None:
            properties = {}

        with self.driver.session() as session:
            query = f"""
            MERGE (from:{from_type} {{name: $from_name}})
            MERGE (to:{to_type} {{name: $to_name}})
            MERGE (from)-[r:{relation_type}]->(to)
            SET r += $properties
            RETURN r
            """
            result = session.run(
                query,
                from_name=from_entity,
                to_name=to_entity,
                properties=properties
            )
            return result.single() is not None

    def search_by_entity(
        self,
        entity_name: str,
        depth: int = 2,
        limit: int = 50
    ) -> Dict[str, Any]:
        """
        根据实体名称检索相关图谱

        Args:
            entity_name: 实体名称
            depth: 搜索深度
            limit: 结果数量限制

        Returns:
            图谱数据，包含nodes和edges
        """
        with self.driver.session() as session:
            # 查询节点及其邻居
            query = f"""
            MATCH path = (n)-[*1..{depth}]-(m)
            WHERE n.name CONTAINS $name
            RETURN n as start_node, m as end_node,
                   [r IN relationships(path) | {{type: type(r), properties: properties(r)}}] as rels
            LIMIT $limit
            """
            result = session.run(
                query,
                name=entity_name,
                limit=limit
            )

            nodes = {}
            edges = []

            for record in result:
                # 处理起始节点
                start_node = dict(record["start_node"])
                start_id = str(start_node.get("elementId", start_node.get("name")))
                nodes[start_id] = {
                    "id": start_id,
                    "label": start_node.get("name", ""),
                    "group": list(start_node.get("labels", ["Concept"]))[0],
                    "properties": start_node
                }

                # 处理结束节点
                end_node = dict(record["end_node"])
                end_id = str(end_node.get("elementId", end_node.get("name")))
                nodes[end_id] = {
                    "id": end_id,
                    "label": end_node.get("name", ""),
                    "group": list(end_node.get("labels", ["Concept"]))[0],
                    "properties": end_node
                }

                # 处理关系
                rels = record["rels"]
                for rel in rels:
                    edges.append({
                        "from": start_id,
                        "to": end_id,
                        "label": rel.get("type", ""),
                        "properties": rel.get("properties", {})
                    })

            return {
                "nodes": list(nodes.values()),
                "edges": edges
            }

    def get_all_nodes(self, limit: int = 100) -> List[Dict[str, Any]]:
        """
        获取所有节点（用于图谱可视化）

        Args:
            limit: 最大返回数量

        Returns:
            节点列表
        """
        with self.driver.session() as session:
            query = """
            MATCH (n)
            RETURN n
            LIMIT $limit
            """
            result = session.run(query, limit=limit)

            nodes = []
            for record in result:
                node = dict(record["n"])
                node_id = str(node.get("elementId", node.get("name")))
                nodes.append({
                    "id": node_id,
                    "label": node.get("name", ""),
                    "group": list(node.get("labels", ["Concept"]))[0],
                    "properties": node
                })

            return nodes

    def get_all_edges(self, limit: int = 200) -> List[Dict[str, Any]]:
        """
        获取所有边（用于图谱可视化）

        Args:
            limit: 最大返回数量

        Returns:
            边列表
        """
        with self.driver.session() as session:
            query = """
            MATCH (from)-[r]->(to)
            RETURN from, to, r
            LIMIT $limit
            """
            result = session.run(query, limit=limit)

            edges = []
            for record in result:
                from_node = dict(record["from"])
                to_node = dict(record["to"])
                rel = dict(record["r"])

                from_id = str(from_node.get("elementId", from_node.get("name")))
                to_id = str(to_node.get("elementId", to_node.get("name")))

                edges.append({
                    "from": from_id,
                    "to": to_id,
                    "label": rel.get("type", rel.get("_type", "")),
                    "properties": rel.get("properties", {})
                })

            return edges

    def get_graph_data(self, limit: int = 100) -> Dict[str, Any]:
        """
        获取完整图谱数据（用于前端可视化）

        Args:
            limit: 节点数量限制

        Returns:
            图谱数据 {nodes, edges}
        """
        nodes = self.get_all_nodes(limit)
        edges = self.get_all_edges(limit * 2)

        return {
            "nodes": nodes,
            "edges": edges
        }

    def execute_cypher(self, cypher: str, parameters: Optional[Dict] = None) -> List[Dict]:
        """
        执行任意Cypher查询

        Args:
            cypher: Cypher查询语句
            parameters: 查询参数

        Returns:
            查询结果列表
        """
        if parameters is None:
            parameters = {}

        with self.driver.session() as session:
            result = session.run(cypher, parameters)
            return [dict(record) for record in result]

    def query_entities_by_keywords(
        self,
        keywords: List[str],
        limit: int = 20
    ) -> List[Dict[str, Any]]:
        """
        根据关键词列表查询相关实体

        Args:
            keywords: 关键词列表
            limit: 每个关键词的最大返回数量

        Returns:
            相关实体列表
        """
        results = []
        with self.driver.session() as session:
            for keyword in keywords:
                query = """
                MATCH (n)
                WHERE n.name CONTAINS $keyword
                RETURN n
                LIMIT $limit
                """
                result = session.run(query, keyword=keyword, limit=limit)
                for record in result:
                    node = dict(record["n"])
                    results.append({
                        "name": node.get("name", ""),
                        "type": list(node.get("labels", ["Concept"]))[0],
                        "properties": node
                    })

        return results

    def clear_all(self):
        """清空所有数据"""
        with self.driver.session() as session:
            session.run("MATCH (n) DETACH DELETE n")
            print("[Neo4j] 所有数据已清空")

    def get_stats(self) -> Dict[str, int]:
        """获取图谱统计信息"""
        with self.driver.session() as session:
            node_count = session.run("MATCH (n) RETURN count(n) as count").single()["count"]
            edge_count = session.run("MATCH ()-[r]->() RETURN count(r) as count").single()["count"]
            return {
                "node_count": node_count,
                "edge_count": edge_count
            }


# 创建全局实例（延迟加载）
_neo4j_instance: Optional[Neo4jStore] = None


def get_neo4j_store() -> Neo4jStore:
    """获取全局Neo4j实例（单例模式）"""
    global _neo4j_instance
    if _neo4j_instance is None:
        _neo4j_instance = Neo4jStore()
    return _neo4j_instance