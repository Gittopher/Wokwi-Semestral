import psycopg2

conn = psycopg2.connect(
    dbname="neondb",
    user="neondb_owner",
    password="npg_YtCgLIAlw70U",
    host="ep-little-bar-a4ksgv35-pooler.us-east-1.aws.neon.tech",
    port="5432",
    sslmode="require"
)

print("Conectado correctamente a InvernaderoDB!")
