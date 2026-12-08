import shutil

def consultar_espaco_hd():
    total, usado, livre = shutil.disk_usage("C:\\")

    return {
        "total": round(total / (1024 ** 3), 2),
        "usado": round(usado / (1024 ** 3), 2),
        "livre": round(livre / (1024 ** 3), 2),
        "percentual_usado": round((usado / total) * 100, 2)
    }
