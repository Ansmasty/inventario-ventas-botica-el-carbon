# Usar PyMySQL como reemplazo de MySQLdb (más compatible con DigitalOcean)
try:
    import pymysql
    pymysql.install_as_MySQLdb()
except ImportError:
    pass
