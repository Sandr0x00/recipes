

export interface Recipe {
    name: string,
    image: string,
    tags: string[],
}

export type Recipes = {
    [key: string]: Recipe
}