import json 
import logging

from fastapi import HTTPException
from models.PokeRequest import PokemonRequest
from utils.database import execute_query_json
from utils.AQueue import AQueue
from utils.ABlob import ABlob


# configurar el logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def delete_pokemon_request(id: int):
    try:
        query_select = "SELECT * FROM pokequeue.requests WHERE id = ?"
        params = (id,)
        result = await execute_query_json(query_select, params)
        request_list = json.loads(result)

        if not request_list:
            raise HTTPException(status_code=404, detail="Request not found")
        
        blob = ABlob()
        try:
            if blob.blob_exists(id):
                blob.delete_blob(id)
                logger.info(f"Blob for request {id} deleted successfully")
            else:
                logger.info(f"No blob found for request {id}, skipping blob deletion")
        except Exception as e:
            logger.error(f"Error checking/deleting blob: {e}")
            raise HTTPException(status_code=500, detail="Error deleting blob from Azure Storage")

        query_delete = "DELETE FROM pokequeue.requests WHERE id = ?"
        await execute_query_json(query_delete, params, True)

        return {"message": f"Request {id} and its blob were deleted successfully"}

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting request {id}: {e}")
        raise HTTPException(status_code=500, detail="Internal Server Error")


async def select_pokemon_request( id: int ):
    try:
        query = "select * from pokequeue.requests where id = ?"
        params = (id,)
        result = await execute_query_json( query , params )
        result_dict = json.loads(result)
        return result_dict
    except Exception as e:
        logger.error( f"Error selecting report request {e}" )
        raise HTTPException( status_code=500 , detail="Internal Server Error" )
    
async def update_pokemon_request( pokemon_request: PokemonRequest) -> dict:
    try:
        query = " exec pokequeue.update_poke_request ?, ?, ? "
        if not pokemon_request.url:
            pokemon_request.url = "";

        params = ( pokemon_request.id, pokemon_request.status, pokemon_request.url  )
        result = await execute_query_json( query , params, True )
        result_dict = json.loads(result)
        return result_dict
    except Exception as e:
        logger.error( f"Error updating report request {e}" )
        raise HTTPException( status_code=500 , detail="Internal Server Error" )


async def insert_pokemon_request( pokemon_request: PokemonRequest) -> dict:
    try:
        query = " exec pokequeue.create_poke_request ? ,? "
        params = ( pokemon_request.pokemon_type, pokemon_request.sample_size, )
        result = await execute_query_json( query , params, True )
        result_dict = json.loads(result)

        await AQueue().insert_message_on_queue( result )

        return result_dict
    except Exception as e:
        logger.error( f"Error inserting report reques {e}" )
        raise HTTPException( status_code=500 , detail="Internal Server Error" )


async def get_all_request() -> dict:
    query = """
        select 
            r.id as ReportId
            , s.description as Status
            , r.type as PokemonType
            , r.url 
            , r.created 
            , r.updated
            , r.sample_size
        from pokequeue.requests r 
        inner join pokequeue.status s 
        on r.id_status = s.id 
    """
    result = await execute_query_json( query  )
    result_dict = json.loads(result)
    blob = ABlob()
    for record in result_dict:
        id = record['ReportId']
        record['url'] = f"{record['url']}?{blob.generate_sas(id)}"
    return result_dict