import { GraphQLError } from "graphql";

export const not_found = (message) => new GraphQLError(message, {
    extensions: {code: 'NOT_FOUND'}
})

export const internal_server_error = (message) => new GraphQLError(message, {
    extensions: { code: 'INTERNAL_SERVER_ERROR' }
  });

export const bad_request = (message) => new GraphQLError(message, {
  extensions: { code: 'BAD_REQUEST' }
});
