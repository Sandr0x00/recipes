

export interface Recipe {
    name: string,
    /** recipe has a main image (static/recipes/<id>/thumbnail_index.jpg) */
    image: boolean,
    tags: string[],
}

export type Recipes = {
    [key: string]: Recipe
}