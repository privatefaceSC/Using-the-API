import flask
from flask import jsonify, make_response, request,render_template
import requests

from . import db_session
from .users import User

blueprint = flask.Blueprint(
    'user_api',
    __name__,
    template_folder='templates'
)

@blueprint.route('/users_show/<int:user_id>', methods=['GET'])
def users_show(user_id):
    db_sess = db_session.create_session()
    user = db_sess.get(User, user_id)
    if user:
        response = requests.get(
            "https://geocode-maps.yandex.ru/1.x/",
            params={
                "apikey": "КЛЮЮЧ",
                "geocode": user.city_from,
                "format": "json"
            }
        )
        data = response.json()
        pos = data["response"]["GeoObjectCollection"]["featureMember"][0]["GeoObject"]["Point"]["pos"]
        lon, lat = pos.split(" ")
        return render_template("user_show.html", user=user, lat=lat, lon=lon)

    else:
        return make_response(jsonify({'error': 'Not found'}), 404)







