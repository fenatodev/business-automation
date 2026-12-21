#!/usr/bin/env python3
"""
Script de backup automático do banco de dados PostgreSQL da Business Automation.
Gera um backup completo do banco usando apenas Python (psycopg), sem depender
de pg_dump instalado no sistema.

Uso:
  uv run python scripts/backup_db.py [--retention 7]

Variáveis de ambiente:
  DATABASE_URL   - URL de conexão PostgreSQL (obrigatório)
  BACKUP_DIR     - Diretório para salvar backups (padrão: ./backups)
  RETENTION_DAYS - Quantos dias manter backups locais (padrão: 7)

Exemplo de uso no crontab (executa todo dia às 02:00):
  0 2 * * * cd /caminho/do/projeto && DATABASE_URL=... uv run python scripts/backup_db.py --retention 7
"""
import sys
import os
import io
from datetime import datetime
from pathlib import Path

# Adiciona o diretório pai ao path para importar app.database
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.database import settings


def parse_db_url(url: str) -> dict:
    """Converte DATABASE_URL (postgresql+psycopg://user:pass@host:port/db) em partes."""
    # Remove o driver prefix se existir
    if url.startswith("postgresql+psycopg://"):
        url = url.replace("postgresql+psycopg://", "postgresql://", 1)

    # Formato: postgresql://user:password@host:port/database
    # Remove o esquema
    without_scheme = url.split("://", 1)[1]

    # Separa autenticação do host
    if "@" in without_scheme:
        auth_part, host_part = without_scheme.split("@", 1)
        if ":" in auth_part:
            user, password = auth_part.split(":", 1)
        else:
            user, password = auth_part, None
    else:
        user, password = None, None
        host_part = without_scheme

    # Separa host:port do database
    if "/" in host_part:
        host_port, database = host_part.split("/", 1)
        # Remove query params do database se houver
        database = database.split("?")[0]
    else:
        host_port, database = host_part, None

    # Separa host e porta
    if ":" in host_port:
        host, port = host_port.split(":", 1)
    else:
        host, port = host_port, "5432"

    return {
        "user": user,
        "password": password,
        "host": host,
        "port": port,
        "database": database,
    }


def main():
    import argparse

    parser = argparse.ArgumentParser(description="Backup do banco PostgreSQL")
    parser.add_argument(
        "--retention",
        type=int,
        default=7,
        help="Quantos dias manter backups locais (padrão: 7)",
    )
    parser.add_argument(
        "--backup-dir",
        type=str,
        default=None,
        help="Diretório para salvar backups (padrão: ./backups)",
    )
    args = parser.parse_args()

    db_url = os.environ.get("DATABASE_URL")
    if not db_url:
        print("ERRO: Variável de ambiente DATABASE_URL não definida.", file=sys.stderr)
        sys.exit(1)

    backup_dir = Path(args.backup_dir or os.environ.get("BACKUP_DIR", "./backups"))
    backup_dir.mkdir(parents=True, exist_ok=True)

    retention_days = args.retention or int(os.environ.get("RETENTION_DAYS", "7"))

    db_info = parse_db_url(db_url)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_filename = f"business_automation_{db_info['database']}_{timestamp}.sql"
    backup_path = backup_dir / backup_filename

    print(f"Iniciando backup do banco '{db_info['database']}'...")
    print(f"Host: {db_info['host']}:{db_info['port']}")
    print(f"Destino: {backup_path}")

    try:
        import psycopg
    except ImportError:
        print("ERRO: psycopg não está instalado. Instale com: uv add psycopg", file=sys.stderr)
        sys.exit(1)

    try:
        conn = psycopg.connect(
            host=db_info["host"],
            port=int(db_info["port"]),
            user=db_info["user"],
            password=db_info["password"],
            dbname=db_info["database"],
        )

        # Obtém lista de tabelas
        tables = []
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT table_name
                FROM information_schema.tables
                WHERE table_schema = 'public'
                AND table_type = 'BASE TABLE'
                ORDER BY table_name
                """
            )
            tables = [row[0] for row in cur.fetchall()]

        if not tables:
            print("AVISO: Nenhuma tabela encontrada no banco de dados.")
            conn.close()
            sys.exit(0)

        # Gera o arquivo SQL
        output = io.StringIO()
        output.write(f"-- Backup do banco {db_info['database']}\n")
        output.write(f"-- Gerado em: {datetime.now().isoformat()}\n")
        output.write(f"-- Servidor: {db_info['host']}:{db_info['port']}\n")
        output.write("\n")
        output.write("SET statement_timeout = 0;\n")
        output.write("SET lock_timeout = 0;\n")
        output.write("SET idle_in_transaction_session_timeout = 0;\n")
        output.write("SET client_encoding = 'UTF8';\n")
        output.write("SET standard_conforming_strings = on;\n")
        output.write("\n")

        for table in tables:
            output.write(f"-- Tabela: {table}\n")
            output.write("\n")

            with conn.cursor() as cur:
                cur.execute(f"SELECT * FROM {table} LIMIT 0")
                col_names = [desc[0] for desc in cur.description]

                col_list = ", ".join(col_names)
                output.write(f"-- Colunas: {col_list}\n")
                output.write(f"\n")

                # Conta registros
                cur.execute(f"SELECT COUNT(*) FROM {table}")
                count = cur.fetchone()[0]
                output.write(f"-- Registros: {count}\n")
                output.write("\n")

                if count > 0:
                    cur.execute(f"SELECT * FROM {table}")
                    rows = cur.fetchall()
                    for row in rows:
                        values = []
                        for val in row:
                            if val is None:
                                values.append("NULL")
                            elif isinstance(val, str):
                                escaped = val.replace("'", "''")
                                values.append(f"'{escaped}'")
                            elif isinstance(val, bytes):
                                values.append(f"\\x{val.hex()}")
                            elif isinstance(val, bool):
                                values.append("true" if val else "false")
                            else:
                                values.append(str(val))

                        output.write(f"INSERT INTO {table} ({col_list}) VALUES ({', '.join(values)});\n")

            output.write("\n")

        # Escreve o arquivo
        with open(backup_path, "w", encoding="utf-8") as f:
            f.write(output.getvalue())

        if not backup_path.exists() or backup_path.stat().st_size == 0:
            print("ERRO: Arquivo de backup não foi gerado ou está vazio.", file=sys.stderr)
            sys.exit(1)

        size_mb = backup_path.stat().st_size / (1024 * 1024)
        print(f"\nBackup concluído com sucesso: {backup_path} ({size_mb:.2f} MB)")

    except Exception as e:
        print(f"ERRO durante o backup: {e}", file=sys.stderr)
        sys.exit(1)
    finally:
        try:
            conn.close()
        except Exception:
            pass

    # Rotaciona backups antigos (remove os com mais de retention_days)
    print(f"\nVerificando backups antigos (retenção: {retention_days} dias)...")
    cutoff = datetime.now().timestamp() - (retention_days * 86400)
    removed = 0
    for backup_file in sorted(backup_dir.glob("business_automation_*.sql")):
        if backup_file.stat().st_mtime < cutoff:
            backup_file.unlink()
            removed += 1
            print(f"  Removido: {backup_file.name}")

    if removed == 0:
        print("  Nenhum backup antigo para remover.")

    print("\nBackup finalizado com sucesso.")


if __name__ == "__main__":
    main()
