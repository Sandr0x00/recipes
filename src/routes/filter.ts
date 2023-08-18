import { isAdmin } from "./cookies";
import type { Recipes } from './recipes';

export function filterClick(filter:string[], tag: string): string[] {
    console.log("flick");
    let idx = filter.indexOf(tag);
    if (idx >= 0) {
        filter.splice(idx, 1);
        filter = [...filter];
    } else {
        filter = [...filter, tag];
    }
    console.log(filter);
    window.history.pushState('','',`/?${filter.join('&')}`);
    return filter;
}

export function clearFilter() {
    window.history.pushState('','','/');
    return [];
}


export function getFilteredData(filter: string[], data: Recipes): Recipes {
    const filteredData: Recipes = {}
    if (filter.length == 0) {
        return data;
    }
    return Object.fromEntries(Object.entries(data).filter(([id, recipe]) => {
        // if (!isAdmin()) {
        //     if (recipe.tags.includes('weed')) {
        //         continue;
        //     }
        //     if (!recipe.image) {
        //         continue;
        //     }
        // }

        for (const f of filter) {
            if (!recipe.tags.includes(f)) {
                return false;
            }
        }
        return true;
    }));
}

