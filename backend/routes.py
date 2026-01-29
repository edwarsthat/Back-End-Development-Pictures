from . import app
import os
import json
from flask import jsonify, request, make_response, abort, url_for  # noqa; F401

SITE_ROOT = os.path.realpath(os.path.dirname(__file__))
json_url = os.path.join(SITE_ROOT, "data", "pictures.json")
data: list = json.load(open(json_url))

######################################################################
# RETURN HEALTH OF THE APP
######################################################################


@app.route("/health")
def health():
    return jsonify(dict(status="OK")), 200

######################################################################
# COUNT THE NUMBER OF PICTURES
######################################################################


@app.route("/count")
def count():
    """return length of data"""
    if data:
        return jsonify(length=len(data)), 200

    return {"message": "Internal server error"}, 500


######################################################################
# GET ALL PICTURES
######################################################################
@app.route("/picture", methods=["GET"])
def get_pictures():
    """return data"""
    if data:
        return jsonify(data), 200

    return {"message": "Internal server error"}, 500

######################################################################
# GET A PICTURE
######################################################################


@app.route("/picture/<int:id>", methods=["GET"])
def get_picture_by_id(id):
    """return id  data"""
    picture = next((item for item in data if item["id"] == id), None)

    if picture:
        return jsonify(picture), 200

    return {"message": "Internal server error"}, 404


######################################################################
# CREATE A PICTURE
######################################################################
@app.route("/picture", methods=["POST"])
def create_picture():
    new_picture = request.get_json()
    pic_id = new_picture.get("id")

    existing_picture = next((item for item in data if item["id"] == pic_id), None)
    
    if existing_picture:
        return jsonify({"Message": f"picture with id {pic_id} already present"}), 302

    data.append(new_picture)
    
    return jsonify(new_picture), 201

######################################################################
# UPDATE A PICTURE
######################################################################

@app.route("/picture/<int:id>", methods=["PUT"])
def update_picture(id):
    # 1. Obtener los nuevos datos del body
    new_data = request.get_json()
    
    # 2. Buscar la imagen en nuestra "base de datos" (la lista data)
    # Usamos enumerate para tener el índice y poder reemplazar el objeto
    for index, picture in enumerate(data):
        if picture["id"] == id:
            # 3. Actualizamos el objeto en la lista
            # El test espera que el objeto actualizado sea el que se guarde
            data[index] = new_data
            return jsonify(data[index]), 200

    # 4. Si no se encuentra el ID
    return jsonify({"message": "Picture not found"}), 404

######################################################################
# DELETE A PICTURE
######################################################################
@app.route("/picture/<int:id>", methods=["DELETE"])
def delete_picture(id):
    global data
    # 1. Buscamos si el elemento existe
    picture = next((item for item in data if item["id"] == id), None)

    if picture:
        # 2. Filtramos la lista para quitar el elemento con ese ID
        data = [item for item in data if item["id"] != id]
        
        # 3. El test espera un 204 (No Content)
        # Importante: el 204 no devuelve cuerpo (JSON), por eso mandamos "" o nada.
        return "", 204

    # 4. Si el ID no existe (caso /picture/100), devolvemos 404
    return jsonify({"message": "Picture not found"}), 404
