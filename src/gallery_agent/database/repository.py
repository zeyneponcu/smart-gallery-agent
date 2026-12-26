
import sqlite3

from gallery_agent.database.repositories.image_repository import (
    add_image,
    get_image_by_id,
    get_image_by_path,
    update_image_metadata,
    get_all_images,
    get_images_page,
    search_images,
    get_recent_images,
    update_image_path,
    get_image_count,
    delete_image,
    delete_images,
    delete_all_images,
)

from gallery_agent.database.repositories.category_repository import (
    get_category_by_code,
    get_all_categories,
)

from gallery_agent.database.repositories.analysis_repository import (
    save_image_analysis,
    get_image_analysis,
    save_ocr_result,
    get_ocr_result,
    get_analyzed_image_count,
)

from gallery_agent.database.repositories.tag_repository import (
    add_tag,
    add_tag_to_image,
    replace_ai_tags_for_image,
    get_image_tags,
    remove_user_tag_from_image,
)

from gallery_agent.database.repositories.album_repository import (
    create_album,
    get_all_albums,
    get_album_by_id,
    rename_album,
    delete_album,
    add_images_to_album,
    remove_images_from_album,
    get_album_images,
    get_album_image_count,
    search_album_images,
    move_images_between_albums,
)
